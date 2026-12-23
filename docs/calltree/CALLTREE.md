# Call tree

Edges: solid = resolved, `?` = guessed by name, `??` = ambiguous, grey = unresolved or library.

| Entry point | Functions | Cut off |
|---|---:|---:|
| [`mtl/__main__.py::<module>`](#mtl__main__pymodule) | 20 | 0 |
| [`pipeline/bus.py::<module>`](#pipelinebuspymodule) | 2 | 0 |
| [`pipeline/eventbrite.py::<module>`](#pipelineeventbritepymodule) | 4 | 0 |
| [`pipeline/main.py::<module>`](#pipelinemainpymodule) | 1 | 0 |
| [`pipeline/metro.py::<module>`](#pipelinemetropymodule) | 2 | 0 |
| [`pipeline/quebec.py::<module>`](#pipelinequebecpymodule) | 4 | 0 |
| [`pipeline/stm.py::<module>`](#pipelinestmpymodule) | 2 | 0 |
| [`pipeline/ticketmaster.py::<module>`](#pipelineticketmasterpymodule) | 5 | 0 |

## `mtl/__main__.py::<module>`

20 functions, 20 calls

```mermaid
flowchart LR
  subgraph g0["mtl/__main__.py"]
    n0["__main__.py<br/><small>module</small>"]
    n1["main<br/><small>mtl/__main__.py:58</small>"]
    n2["build_pollers<br/><small>mtl/__main__.py:33</small>"]
    n6["build_pollers.session_fetch<br/><small>mtl/__main__.py:38</small>"]
  end
  subgraph g1["mtl/config.py"]
    n3["load_config<br/><small>mtl/config.py:23</small>"]
  end
  subgraph g2["mtl/server.py"]
    n4["State.__init__<br/><small>mtl/server.py:54</small>"]
    n5["make_server<br/><small>mtl/server.py:81</small>"]
  end
  subgraph g3["mtl/jobs.py"]
    n7["JobsFeed.__init__<br/><small>mtl/jobs.py:194</small>"]
    n12["JobsFeed._json<br/><small>mtl/jobs.py:202</small>"]
    n13["simplify_items<br/><small>mtl/jobs.py:132</small>"]
    n15["_day<br/><small>mtl/jobs.py:113</small>"]
    n16["_item<br/><small>mtl/jobs.py:122</small>"]
    n17["classify<br/><small>mtl/jobs.py:73</small>"]
    n18["regions<br/><small>mtl/jobs.py:95</small>"]
  end
  subgraph g4["mtl/poller.py"]
    n8["Poller.__init__<br/><small>mtl/poller.py:20</small>"]
  end
  subgraph g5["mtl/tech.py"]
    n9["TechFeed.__init__<br/><small>mtl/tech.py:191</small>"]
  end
  subgraph g6["mtl/cache.py"]
    n10["Snapshot.__init__<br/><small>mtl/cache.py:10</small>"]
  end
  subgraph g7["mtl/metrics.py"]
    n11["Metrics.__init__<br/><small>mtl/metrics.py:13</small>"]
  end
  subgraph g8["mtl/sources.py"]
    n14["Collector.__init__<br/><small>mtl/sources.py:45</small>"]
    n19["safe_https<br/><small>mtl/sources.py:18</small>"]
  end
  n0 --> n1
  n1 --> n2
  n1 --> n3
  n1 --> n4
  n1 --> n5
  n2 --> n6
  n2 --> n7
  n2 --> n8
  n2 --> n9
  n4 --> n10
  n4 --> n11
  n7 --> n12
  n7 --> n13
  n7 --> n14
  n9 --> n14
  n13 --> n15
  n13 --> n16
  n16 --> n17
  n16 --> n18
  n16 --> n19
  classDef faint fill:#eee,stroke:#bbb,color:#777
```

## `pipeline/bus.py::<module>`

2 functions, 1 calls

```mermaid
flowchart LR
  subgraph g0["pipeline/bus.py"]
    n0["bus.py<br/><small>module</small>"]
    n1["fetch_stm_positions<br/><small>pipeline/bus.py:9</small>"]
  end
  n0 --> n1
  classDef faint fill:#eee,stroke:#bbb,color:#777
```

## `pipeline/eventbrite.py::<module>`

4 functions, 3 calls

```mermaid
flowchart LR
  subgraph g0["pipeline/eventbrite.py"]
    n0["eventbrite.py<br/><small>module</small>"]
    n1["fetch<br/><small>pipeline/eventbrite.py:75</small>"]
    n2["_normalize_record<br/><small>pipeline/eventbrite.py:47</small>"]
    n3["_parse_datetime<br/><small>pipeline/eventbrite.py:37</small>"]
  end
  n0 --> n1
  n1 --> n2
  n2 --> n3
  classDef faint fill:#eee,stroke:#bbb,color:#777
```

## `pipeline/main.py::<module>`

1 functions, 0 calls

```mermaid
flowchart LR
  subgraph g0["pipeline/main.py"]
    n0["main.py<br/><small>module</small>"]
  end
  classDef faint fill:#eee,stroke:#bbb,color:#777
```

## `pipeline/metro.py::<module>`

2 functions, 1 calls

```mermaid
flowchart LR
  subgraph g0["pipeline/metro.py"]
    n0["metro.py<br/><small>module</small>"]
    n1["fetch_metro_status<br/><small>pipeline/metro.py:6</small>"]
  end
  n0 --> n1
  classDef faint fill:#eee,stroke:#bbb,color:#777
```

## `pipeline/quebec.py::<module>`

4 functions, 3 calls

```mermaid
flowchart LR
  subgraph g0["pipeline/quebec.py"]
    n0["quebec.py<br/><small>module</small>"]
    n1["fetch<br/><small>pipeline/quebec.py:51</small>"]
    n2["_normalize_record<br/><small>pipeline/quebec.py:26</small>"]
    n3["_parse_datetime<br/><small>pipeline/quebec.py:14</small>"]
  end
  n0 --> n1
  n1 --> n2
  n2 --> n3
  classDef faint fill:#eee,stroke:#bbb,color:#777
```

## `pipeline/stm.py::<module>`

2 functions, 1 calls

```mermaid
flowchart LR
  subgraph g0["pipeline/stm.py"]
    n0["stm.py<br/><small>module</small>"]
    n1["fetch_stm_service_status<br/><small>pipeline/stm.py:8</small>"]
  end
  n0 --> n1
  classDef faint fill:#eee,stroke:#bbb,color:#777
```

## `pipeline/ticketmaster.py::<module>`

5 functions, 4 calls

```mermaid
flowchart LR
  subgraph g0["pipeline/ticketmaster.py"]
    n0["ticketmaster.py<br/><small>module</small>"]
    n1["fetch<br/><small>pipeline/ticketmaster.py:91</small>"]
    n2["_normalize_record<br/><small>pipeline/ticketmaster.py:55</small>"]
    n3["_extract_price_text<br/><small>pipeline/ticketmaster.py:40</small>"]
    n4["_parse_datetime<br/><small>pipeline/ticketmaster.py:30</small>"]
  end
  n0 --> n1
  n1 --> n2
  n2 --> n3
  n2 --> n4
  classDef faint fill:#eee,stroke:#bbb,color:#777
```
