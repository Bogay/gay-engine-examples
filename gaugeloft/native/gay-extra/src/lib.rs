//! Gaugeloft's native plugins, added to GAY Engine's own through cargo's
//! `[patch]` (`GAY_PLUGINS=gaugeloft/native/gay-extra`; the engine's
//! docs/plugins.md, "A plugin of your own").

pub use gay_plugin;
use gay_plugin::NativePlugin;

/// sysstat: this machine's counters, as a source and pure rate helpers.
pub static PLUGINS: &[&dyn NativePlugin] = &[&gay_sysstat::SysStat];
