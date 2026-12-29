# Podbinder

You are the scheduler of a small Kubernetes cluster. Pods wait in Pending until you bind each to a
node, and you keep the service level objective through a five minute evening peak. The cluster is
simulated in the game: nothing here talks to a real API server.

```bash
gay run podbinder
```

A prototype, to see whether the loop is worth more. It follows two earlier proofs of concept of
the same idea, which both drove a real API server through KWOK; this one keeps the rules in one
place and spends its effort on the play.

## Playing

Click a Pending pod, then a node: that binds it, and the next Pending pod is in your hand. A node
takes a pod by its requests, as the real scheduler does, and refuses in the scheduler's words
(`Insufficient cpu`, an untolerated taint, a volume in another zone). What a pod then uses is
another matter. On each node the white mark is what its pods asked for and the fill is what they
use: a node over its cores throttles every pod on it.

The map shows where the requests come from. Zone a stands at Taipei and zone b at Oregon, each
request is a dot flying from a city to the zone that answers it (a zone's share is its share of
the `web` pods that serve), and a red dot is one that fails or comes back late. Under each
running pod a line shows how busy it is, red when it has more to do than it can serve.

| Key | What it does |
|---|---|
| click | picks a pod or a node; with a Pending pod in hand, binds it to the node clicked |
| X | deletes the picked pod (its controller makes another, Pending), or drains and removes the picked node |
| A, B | buys a node in zone a or zone b (6 a minute, ready in 8 seconds) |
| S | buys a spot node in zone b (2 a minute, tainted, and reclaimed late in the peak) |
| 1, 2, 3 | from 2:30, switch on LeastAllocated, PodTopologySpread and the Cluster Autoscaler |
| Space | pauses |

## The cluster

- Three Deployments serve the users: `web` and `api`, scaled with the traffic, and one `db`
  whose volume keeps it in zone a. A request passes all three, and the worst tier decides
  whether it comes back in time.
- A CronJob makes `job` pods that ask for 100m and use 1800m. Each one finished takes 15 off
  the bill; each one next to the wrong neighbours makes them late.
- The health bar is the error budget: 5 requests in a hundred may fail or be late, counted over
  the last two minutes. It fills again as bad minutes leave the window. At nothing the game is over.
- Late in the peak a node fails and the spot nodes are reclaimed.
- The three rules see requests, not use, so they bind fast and still need watching.

## Tests

`tests/rules.ys` checks what the scheduler may do. `tests/peak.ys` plays the five minutes three
ways: nobody binding (the budget is spent), the three rules alone (they do not live through the
failed node), and a careful hand that looks at use and keeps spare room (it wins).
