//! Gaugeloft's native plugin, `sysstat`: this machine's counters for a
//! system monitor written in YS.
//!
//! ```yaml
//! defn config():
//!   requires: [tui, sysstat]
//!
//! fx(s source-call("sysstat" "sample" "smp"))   # ask for the counters now
//! s2 =: source-value(in "smp")          # ... a later input brings them
//! use =: sys-cpu(s.prev s2)             # {"total" 0.23 "cores" [0.1 0.4 ...]}
//! top =: sys-top(s.prev s2 {"n" 12})    # the 12 busiest processes since prev
//! ```
//!
//! The engine asks native plugins to be pure: the same answer for the same
//! arguments, nothing kept between calls. A system monitor can't be, so the
//! part that reads the machine is a **source** (the engine's docs/plugins.md,
//! "Sources"):
//!
//! - The source's `sample` call reads the kernel's running totals (CPU
//!   ticks, bytes, each process's ticks) and answers them as plain data in a
//!   later input. Being input, `--record` keeps it and a replay, `shot` or
//!   `test` gets the same samples without reading /proc. A rate needs two
//!   samples, so the game keeps the last one in its state.
//! - `sys-cpu` and `sys-top` are pure: two samples in, rates out. They are
//!   the work YS would do slowly (a few hundred processes matched by pid and
//!   sorted, every second), and they give the same answer for a recorded
//!   sample as for a live one, which is how the app's tests, shots and its
//!   browser build work without /proc.
//!
//! The process table in a sample is flat (one vector per column), because
//! every ysc vector costs a few KB: a map per process would be hundreds.

use gay_plugin::source::{Json, SourceBackend, SourceOp, SourceOpKind};
use gay_plugin::{NativeFunction, NativePlugin};
use std::collections::HashMap;
use gay_ys::eval::{R, err};
use gay_ys::map::Map;
use gay_ys::value::{Value, pr_str};

/// The plugin, as the engine's `ysc_host::plugins` lists it.
pub struct SysStat;

static FUNCTIONS: &[NativeFunction] = &[
    NativeFunction {
        name: "sys-cpu",
        args: "prev curr",
        min_args: 2,
        doc: "How busy the CPU was between two samples: {\"total\" 0..1 \"cores\" [0..1 ...]}; zeros without prev.",
        f: sys_cpu,
    },
    NativeFunction {
        name: "sys-top",
        args: "prev curr opts?",
        min_args: 2,
        doc: "The processes of curr with their CPU use since prev (1.0 = one core), sorted: {\"rows\" [{pid name state cpu rss threads}] \"count\" n}. opts: n, by (cpu mem pid name), find.",
        f: sys_top,
    },
];

impl NativePlugin for SysStat {
    fn name(&self) -> &'static str {
        "sysstat"
    }

    fn description(&self) -> &'static str {
        "This machine's CPU, memory, network and process counters (Linux /proc), and rates from two samples (the source call sample, sys-cpu, sys-top)."
    }

    fn functions(&self) -> &'static [NativeFunction] {
        FUNCTIONS
    }

    fn version(&self) -> Option<&'static str> {
        Some(env!("CARGO_PKG_VERSION"))
    }

    fn license(&self) -> Option<&'static str> {
        Some(env!("CARGO_PKG_LICENSE"))
    }

    fn source(&self) -> Option<Box<dyn SourceBackend>> {
        Some(Box::new(Sampler))
    }

    fn source_ops(&self) -> &'static [SourceOp] {
        SOURCE_OPS
    }
}

static SOURCE_OPS: &[SourceOp] = &[SourceOp {
    name: "sample",
    kind: SourceOpKind::Call,
    args: "",
    doc: "This machine's counters now, from Linux's /proc: time (uptime s), clock (unix s), cpu and cores (ticks), mem, load, tasks, net, procs (columns). {\"supported\" false} elsewhere.",
}];

/// The source. On the desktop the engine runs it on a thread of its own, so
/// a slow read of /proc holds up nothing; in the browser (no /proc) it
/// answers `{"supported" false "os" "web"}`.
struct Sampler;

impl SourceBackend for Sampler {
    fn call(&mut self, op: &str, _args: &Json) -> Result<Json, String> {
        match op {
            // sys_sample answers its own errors as {"supported" false "error" ...}.
            "sample" => sys_sample(&[]).map(|v| gay_ys::value::to_json(&v)).map_err(|_| "sysstat: sample failed".to_string()),
            _ => Err(format!("sysstat has no call {op} (it has sample)")),
        }
    }
}

// ------------------------------------------------------------- the sample

fn s(k: &str) -> Value {
    Value::str(k)
}

fn map(pairs: Vec<(&str, Value)>) -> Value {
    Value::map(Map::from_distinct(pairs.into_iter().map(|(k, v)| (s(k), v)).collect()))
}

fn ints(v: impl IntoIterator<Item = i64>) -> Value {
    Value::Vec(v.into_iter().map(Value::Int).collect())
}

/// A counter as YS's integer (counters are u64; none get near i64's top).
fn int(v: u64) -> Value {
    Value::Int(v.min(i64::MAX as u64) as i64)
}

#[cfg(not(target_os = "linux"))]
fn unsupported() -> Value {
    // wasm32-unknown-unknown (the browser) has no OS name.
    let os = if std::env::consts::OS.is_empty() { "web" } else { std::env::consts::OS };
    map(vec![("supported", Value::Bool(false)), ("os", s(os))])
}

fn sys_sample(_: &[Value]) -> R<Value> {
    #[cfg(target_os = "linux")]
    {
        match linux::sample() {
            Ok(v) => Ok(v),
            // /proc missing or unreadable (a sandbox): say so as data, the
            // way another OS does, rather than stopping the app.
            Err(e) => Ok(map(vec![
                ("supported", Value::Bool(false)),
                ("os", s("linux")),
                ("error", s(&format!("sysstat sample: {e}"))),
            ])),
        }
    }
    #[cfg(not(target_os = "linux"))]
    {
        Ok(unsupported())
    }
}

#[cfg(target_os = "linux")]
mod linux {
    use super::*;
    use procfs::{Current, CurrentSI, KernelStats, LoadAverage, Meminfo, Uptime};

    /// The eight tick counters of a cpu line, in /proc/stat's order.
    fn ticks(c: &procfs::CpuTime) -> Value {
        ints([
            c.user,
            c.nice,
            c.system,
            c.idle,
            c.iowait.unwrap_or(0),
            c.irq.unwrap_or(0),
            c.softirq.unwrap_or(0),
            c.steal.unwrap_or(0),
        ]
        .map(|t| t.min(i64::MAX as u64) as i64))
    }

    pub fn sample() -> Result<Value, procfs::ProcError> {
        let ks = KernelStats::current()?;
        let mem = Meminfo::current()?;
        let load = LoadAverage::current()?;
        let up = Uptime::current()?;
        let page = procfs::page_size();
        let hz = procfs::ticks_per_second();

        let (mut rx, mut tx) = (0u64, 0u64);
        if let Ok(devs) = procfs::net::dev_status() {
            for (name, d) in devs {
                if name != "lo" {
                    rx += d.recv_bytes;
                    tx += d.sent_bytes;
                }
            }
        }

        // The process table, one column each. A process can end while it is
        // read; it is left out.
        let mut cols: [Vec<Value>; 6] = Default::default();
        let mut rows: Vec<procfs::process::Stat> = procfs::process::all_processes()?
            .filter_map(|p| p.ok()?.stat().ok())
            .collect();
        rows.sort_by_key(|st| st.pid);
        for st in rows {
            cols[0].push(Value::Int(st.pid as i64));
            cols[1].push(s(&st.comm));
            cols[2].push(s(&st.state.to_string()));
            cols[3].push(int(st.utime + st.stime));
            cols[4].push(int(st.rss * page));
            cols[5].push(Value::Int(st.num_threads));
        }
        let [pid, name, state, tks, rss, threads] = cols.map(|c| Value::Vec(c.into_iter().collect()));

        let host = std::fs::read_to_string("/proc/sys/kernel/hostname").unwrap_or_default();
        let kb = |v: u64| int(v); // procfs gives Meminfo in bytes already
        Ok(map(vec![
            ("supported", Value::Bool(true)),
            ("os", s("linux")),
            ("host", s(host.trim())),
            ("time", Value::Float(up.uptime)),
            ("clock", Value::Float(std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_secs_f64()).unwrap_or(0.0))),
            ("hz", int(hz)),
            ("cpu", ticks(&ks.total)),
            ("cores", Value::Vec(ks.cpu_time.iter().map(ticks).collect())),
            (
                "mem",
                map(vec![
                    ("total", kb(mem.mem_total)),
                    ("available", kb(mem.mem_available.unwrap_or(mem.mem_free))),
                    ("free", kb(mem.mem_free)),
                    ("cached", kb(mem.cached)),
                    ("buffers", kb(mem.buffers)),
                    ("swap-total", kb(mem.swap_total)),
                    ("swap-free", kb(mem.swap_free)),
                ]),
            ),
            (
                "load",
                Value::Vec([load.one, load.five, load.fifteen].into_iter().map(|f| Value::Float(f as f64)).collect()),
            ),
            (
                "tasks",
                map(vec![
                    ("running", int(ks.procs_running.unwrap_or(0) as u64)),
                    ("blocked", int(ks.procs_blocked.unwrap_or(0) as u64)),
                    ("forks", int(ks.processes)),
                    ("switches", int(ks.ctxt)),
                ]),
            ),
            ("net", map(vec![("rx", int(rx)), ("tx", int(tx))])),
            (
                "procs",
                map(vec![("pid", pid), ("name", name), ("state", state), ("ticks", tks), ("rss", rss), ("threads", threads)]),
            ),
        ]))
    }
}

// ------------------------------------------------------------- the rates

fn get<'a>(m: &'a Value, k: &str) -> Option<&'a Value> {
    match m {
        Value::Map(m) => m.get(&s(k)),
        _ => None,
    }
}

fn items(v: Option<&Value>) -> Vec<&Value> {
    match v {
        Some(Value::Vec(x)) => x.iter().collect(),
        Some(Value::List(l)) => l.as_slice().iter().collect(),
        _ => vec![],
    }
}

fn num(v: Option<&Value>) -> f64 {
    match v {
        Some(Value::Int(i)) => *i as f64,
        Some(Value::Float(f)) => *f,
        _ => 0.0,
    }
}

fn is_sample(v: &Value) -> bool {
    matches!(get(v, "supported"), Some(Value::Bool(true)))
}

fn want_sample(fname: &str, what: &str, v: &Value) -> R<()> {
    match v {
        Value::Nil => Ok(()),
        Value::Map(_) => Ok(()),
        other => err(format!("{fname}: {what} should be a sample from the sysstat source (or nil), got {} {}", other.type_name(), pr_str(other))),
    }
}

/// The busy share of one cpu line between two samples: everything but idle
/// and iowait, over all of it.
fn busy(a: &[&Value], b: &[&Value]) -> f64 {
    if a.len() < 5 || b.len() < 5 {
        return 0.0;
    }
    let d: Vec<f64> = (0..b.len().min(a.len())).map(|i| (num(Some(b[i])) - num(Some(a[i]))).max(0.0)).collect();
    let all: f64 = d.iter().sum();
    if all <= 0.0 {
        return 0.0;
    }
    ((all - d[3] - d[4]) / all).clamp(0.0, 1.0)
}

fn sys_cpu(a: &[Value]) -> R<Value> {
    const F: &str = "sys-cpu";
    want_sample(F, "prev", &a[0])?;
    want_sample(F, "curr", &a[1])?;
    let (prev, curr) = (&a[0], &a[1]);
    let cores_b = items(get(curr, "cores"));
    if !is_sample(curr) || !is_sample(prev) {
        let zeros = Value::Vec(cores_b.iter().map(|_| Value::Float(0.0)).collect());
        return Ok(map(vec![("total", Value::Float(0.0)), ("cores", zeros)]));
    }
    let total = busy(&items(get(prev, "cpu")), &items(get(curr, "cpu")));
    let cores_a = items(get(prev, "cores"));
    let cores = cores_b
        .iter()
        .enumerate()
        .map(|(i, b)| {
            let a = cores_a.get(i).map(|v| items(Some(v))).unwrap_or_default();
            Value::Float(busy(&a, &items(Some(b))))
        })
        .collect();
    Ok(map(vec![("total", Value::Float(total)), ("cores", Value::Vec(cores))]))
}

struct Row {
    pid: i64,
    name: Value,
    state: Value,
    cpu: f64,
    rss: i64,
    threads: i64,
}

fn sys_top(a: &[Value]) -> R<Value> {
    const F: &str = "sys-top";
    want_sample(F, "prev", &a[0])?;
    want_sample(F, "curr", &a[1])?;
    let opts = a.get(2).cloned().unwrap_or(Value::Nil);
    if let Value::Map(m) = &opts {
        for (k, _) in m.iter() {
            let ok = matches!(k, Value::Str(k) if ["n", "by", "find"].contains(&&**k));
            if !ok {
                return err(format!("{F}: unknown option {} (it takes n, by and find)", pr_str(k)));
            }
        }
    } else if !matches!(opts, Value::Nil) {
        return err(format!("{F}: opts should be a map, got {}", opts.type_name()));
    }
    let n = match get(&opts, "n") {
        None | Some(Value::Nil) => usize::MAX,
        Some(Value::Int(i)) if *i >= 0 => *i as usize,
        Some(other) => return err(format!("{F}: n should be a whole number 0 or more, got {}", pr_str(other))),
    };
    let by = match get(&opts, "by") {
        None | Some(Value::Nil) => "cpu".to_string(),
        Some(Value::Str(b)) if ["cpu", "mem", "pid", "name"].contains(&&**b) => b.to_string(),
        Some(other) => return err(format!("{F}: by should be cpu, mem, pid or name, got {}", pr_str(other))),
    };
    let find = match get(&opts, "find") {
        None | Some(Value::Nil) => String::new(),
        Some(Value::Str(f)) => f.to_lowercase(),
        Some(other) => return err(format!("{F}: find should be a string, got {}", pr_str(other))),
    };
    let (prev, curr) = (&a[0], &a[1]);
    if !is_sample(curr) {
        return Ok(map(vec![("rows", Value::Vec(Default::default())), ("count", Value::Int(0))]));
    }

    // Each process's ticks in prev, by pid. A pid seen only in curr is new
    // since prev: its ticks all count (it started in between).
    let mut before: HashMap<i64, f64> = HashMap::new();
    if is_sample(prev) {
        let p = get(prev, "procs");
        for (pid, t) in items(p.and_then(|p| get(p, "pid"))).iter().zip(items(p.and_then(|p| get(p, "ticks")))) {
            if let Value::Int(pid) = pid {
                before.insert(*pid, num(Some(t)));
            }
        }
    }
    let dt = if is_sample(prev) { num(get(curr, "time")) - num(get(prev, "time")) } else { 0.0 };
    let hz = num(get(curr, "hz")).max(1.0);

    let p = get(curr, "procs");
    let col = |k: &str| items(p.and_then(|p| get(p, k)));
    let (pids, names, states, tks, rss, threads) = (col("pid"), col("name"), col("state"), col("ticks"), col("rss"), col("threads"));
    let mut rows = Vec::with_capacity(pids.len());
    for i in 0..pids.len() {
        let Value::Int(pid) = pids[i] else { continue };
        let name = names.get(i).map(|v| (*v).clone()).unwrap_or(Value::Nil);
        if !find.is_empty() {
            let Value::Str(nm) = &name else { continue };
            if !nm.to_lowercase().contains(&find) && !pid.to_string().contains(&find) {
                continue;
            }
        }
        let t = num(tks.get(i).copied());
        let cpu = if dt > 0.0 {
            let d = (t - before.get(pid).copied().unwrap_or(0.0)).max(0.0);
            d / hz / dt
        } else {
            0.0
        };
        rows.push(Row {
            pid: *pid,
            name,
            state: states.get(i).map(|v| (*v).clone()).unwrap_or(Value::Nil),
            cpu,
            rss: num(rss.get(i).copied()) as i64,
            threads: num(threads.get(i).copied()) as i64,
        });
    }
    let name_of = |r: &Row| match &r.name {
        Value::Str(s) => s.to_lowercase(),
        _ => String::new(),
    };
    match by.as_str() {
        "cpu" => rows.sort_by(|a, b| b.cpu.total_cmp(&a.cpu).then(b.rss.cmp(&a.rss)).then(a.pid.cmp(&b.pid))),
        "mem" => rows.sort_by(|a, b| b.rss.cmp(&a.rss).then(a.pid.cmp(&b.pid))),
        "name" => rows.sort_by(|a, b| name_of(a).cmp(&name_of(b)).then(a.pid.cmp(&b.pid))),
        _ => rows.sort_by_key(|r| r.pid),
    }
    let count = rows.len();
    // Rounded to 0.1% so a table doesn't print 0.30000000000000004.
    let out = rows
        .into_iter()
        .take(n)
        .map(|r| {
            map(vec![
                ("pid", Value::Int(r.pid)),
                ("name", r.name),
                ("state", r.state),
                ("cpu", Value::Float((r.cpu * 1000.0).round() / 1000.0)),
                ("rss", Value::Int(r.rss)),
                ("threads", Value::Int(r.threads)),
            ])
        })
        .collect();
    Ok(map(vec![("rows", Value::Vec(out)), ("count", Value::Int(count as i64))]))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn sample(time: f64, cpu: [i64; 8], procs: &[(i64, &str, i64, i64)]) -> Value {
        map(vec![
            ("supported", Value::Bool(true)),
            ("time", Value::Float(time)),
            ("hz", Value::Int(100)),
            ("cpu", ints(cpu)),
            ("cores", Value::Vec([ints(cpu)].into_iter().collect())),
            (
                "procs",
                map(vec![
                    ("pid", ints(procs.iter().map(|p| p.0))),
                    ("name", Value::Vec(procs.iter().map(|p| s(p.1)).collect())),
                    ("state", Value::Vec(procs.iter().map(|_| s("S")).collect())),
                    ("ticks", ints(procs.iter().map(|p| p.2))),
                    ("rss", ints(procs.iter().map(|p| p.3))),
                    ("threads", ints(procs.iter().map(|_| 1))),
                ]),
            ),
        ])
    }

    fn f(v: Option<&Value>) -> f64 {
        num(v)
    }

    #[test]
    fn cpu_is_busy_over_all() {
        let a = sample(0.0, [100, 0, 100, 800, 0, 0, 0, 0], &[]);
        let b = sample(1.0, [130, 0, 120, 850, 0, 0, 0, 0], &[]);
        let r = sys_cpu(&[a, b.clone()]).ok().unwrap();
        assert!((f(get(&r, "total")) - 0.5).abs() < 1e-9);
        let r = sys_cpu(&[Value::Nil, b]).ok().unwrap();
        assert_eq!(f(get(&r, "total")), 0.0);
        assert_eq!(items(get(&r, "cores")).len(), 1);
    }

    #[test]
    fn top_sorts_and_finds() {
        let a = sample(10.0, [0; 8], &[(1, "init", 100, 10), (7, "gay-engine", 500, 300), (9, "cargo", 0, 50)]);
        let b = sample(12.0, [0; 8], &[(1, "init", 100, 10), (7, "gay-engine", 650, 300), (9, "cargo", 50, 50), (12, "rustc", 20, 900)]);
        let r = sys_top(&[a.clone(), b.clone()]).ok().unwrap();
        let rows = items(get(&r, "rows"));
        let pids: Vec<f64> = rows.iter().map(|r| f(get(r, "pid"))).collect();
        assert_eq!(pids, vec![7.0, 9.0, 12.0, 1.0]);
        assert!((f(get(rows[0], "cpu")) - 0.75).abs() < 1e-9); // 150 ticks / 100 Hz / 2 s
        assert!((f(get(rows[2], "cpu")) - 0.1).abs() < 1e-9); // new since prev: all its 20 ticks count
        let opts = map(vec![("by", s("mem")), ("n", Value::Int(2)), ("find", s("R"))]);
        let r = sys_top(&[a, b, opts]).ok().unwrap();
        let rows = items(get(&r, "rows"));
        assert_eq!(f(get(&r, "count")), 2.0); // cargo and rustc
        assert_eq!(f(get(rows[0], "pid")), 12.0);
        let bad = map(vec![("sort", s("cpu"))]);
        assert!(sys_top(&[Value::Nil, Value::Nil, bad]).is_err());
    }

    #[test]
    fn the_source_answers_samples_as_json() {
        let mut src = SysStat.source().unwrap();
        let v = src.call("sample", &Json::Null).unwrap();
        if cfg!(target_os = "linux") {
            assert_eq!(v["supported"], Json::Bool(true));
            assert!(v["procs"].is_object(), "{v}");
        } else {
            assert_eq!(v["supported"], Json::Bool(false));
        }
        assert!(src.call("nope", &Json::Null).unwrap_err().contains("has sample"));
        assert_eq!(SysStat.source_ops().iter().map(|o| o.name).collect::<Vec<_>>(), ["sample"]);
    }

    #[cfg(target_os = "linux")]
    #[test]
    fn live_sample_has_this_process() {
        let v = sys_sample(&[]).ok().unwrap();
        assert!(is_sample(&v), "{}", pr_str(&v));
        let me = std::process::id() as i64;
        let pids = items(get(get(&v, "procs").unwrap(), "pid"));
        assert!(pids.iter().any(|p| matches!(p, Value::Int(i) if *i == me)));
        assert!(!items(get(&v, "cores")).is_empty());
    }

    /// How long a sample and the rates take: `cargo test --release -p gay-sysstat -- --ignored --nocapture`.
    #[cfg(target_os = "linux")]
    #[test]
    #[ignore]
    fn speed() {
        let t = std::time::Instant::now();
        let a = sys_sample(&[]).ok().unwrap();
        let sample = t.elapsed();
        std::thread::sleep(std::time::Duration::from_millis(200));
        let b = sys_sample(&[]).ok().unwrap();
        let t = std::time::Instant::now();
        for _ in 0..100 {
            sys_cpu(&[a.clone(), b.clone()]).ok().unwrap();
            sys_top(&[a.clone(), b.clone(), map(vec![("n", Value::Int(300))])]).ok().unwrap();
        }
        let n = items(get(get(&b, "procs").unwrap(), "pid")).len();
        println!("sample: {sample:?} for {n} processes; sys-cpu + sys-top: {:?}", t.elapsed() / 100);
    }
}
