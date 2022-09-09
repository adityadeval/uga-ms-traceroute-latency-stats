# Traceroute Latency Statistics

***Traceroute Statistics*** is a Python command-line tool that runs `traceroute` against a target several times, computes the minimum, maximum, average and median latency of every hop, and draws the distribution per hop as a box plot. The plot shows at a glance which hop on a path is slow and how much it varies.

- **Course:** CSCI 6760 Computer Networks, University of Georgia (UGA), Fall 2022 (Project 1), part of my M.S. in Computer Science
- **Stack:** Python, `jc`, Matplotlib
- **Team:** individual project

## How it works

1. The tool runs `traceroute` through [`jc`](https://github.com/kellyjonbrazil/jc), which turns the text output into JSON.
2. For every hop it collects the hosts that answered and the round-trip time of each probe.
3. It computes the minimum, maximum, average and median latency per hop.
4. It writes the statistics to a JSON file and saves a box plot (one box per hop) with matplotlib.
5. With `-n` it repeats the whole run several times, with an optional pause (`-d`) between runs, and writes one JSON file and one plot per run.
6. With `--test` it does not call `traceroute` at all: it reads saved traceroute outputs from a folder and computes the same statistics from them.

## Run it

Needs Linux or macOS with `traceroute` installed, and Python 3.

```bash
pip install -r requirements.txt

# one run
python trstats.py -t example.com -o stats.json -g latency.png

# five runs, two seconds apart, at most 20 hops
python trstats.py -t example.com -n 5 -d 2 -m 20 -o stats.json -g latency.png

# no network needed: compute the statistics from the saved runs in this repository
python trstats.py --test examples/saved-runs -o stats.json -g latency.png
```

| Option | Meaning |
|---|---|
| `-t TARGET` | Domain name or IP address to trace. |
| `-o FILE` | Path of the JSON output. Required. |
| `-g FILE` | Path of the box plot image. Required. |
| `-n RUNS` | Number of runs. Each run writes its own files: `stats-0.json`, `stats-1.json`, ... |
| `-d SECONDS` | Pause between runs. |
| `-m MAX_HOPS` | Maximum number of hops. |
| `--test DIR` | Folder of saved traceroute outputs, one file per run. Overrides the options above; `traceroute` is not called. |

## Example run

One run toward `google.com`, limited to four hops with `-m 4`, on the university network. The JSON holds one object per hop ([full file](./examples/stats-run-0.json)):

```json
[
    {
        "avg": 1.472,
        "hop": 1,
        "hosts": ["172.17.149.1", "172.17.149.1", "172.17.149.1"],
        "max": 2.184,
        "med": 1.348,
        "min": 0.883
    },
    {
        "avg": 0.549,
        "hop": 2,
        "hosts": ["172.19.52.65", "172.19.52.65", "172.19.52.65"],
        "max": 0.607,
        "med": 0.548,
        "min": 0.492
    }
]
```

The box plot of the same run: one box per hop, latency in milliseconds. Hop 2 is fast and steady; hop 1 varies the most.

![Box plot of latency per hop](./examples/latency-run-0.png)

That run is the first of five (`-t google.com -n 5 -d 3 -m 4`). Every run writes its own plot; runs 1 to 4:

| | |
|---|---|
| ![Run 1](./docs/latency-2022-run-1.png) | ![Run 2](./docs/latency-2022-run-2.png) |
| ![Run 3](./docs/latency-2022-run-3.png) | ![Run 4](./docs/latency-2022-run-4.png) |

Hop 2 is the fastest in every run and varies by less than 0.2 ms; hop 1 varies by 0.7 to 1.3 ms.

### A longer path

Seven hops to `example.com` from a home network:

```bash
python trstats.py -t example.com -n 1 -m 20 -o out2/stats.json -g out2/latency.png
```

```json
    {
        "avg": 10.026,
        "hop": 6,
        "hosts": [
            "108.162.235.157",
            "108.162.235.135",
            "108.162.235.155"
        ],
        "max": 19.412,
        "med": 5.358,
        "min": 5.309
    },
```

![Box plot of a seven-hop path](./docs/latency-example-com.png)

Latency rises over the first four hops and then stays near 5 ms. At hop 6, three different routers answered and one probe took 19.4 ms: the average is 10.0 ms, the median 5.4 ms.

## Key takeaways

- Driving a command-line network tool from Python and treating its output as structured data instead of text.
- Median versus average for latency: one slow probe shifts the average far more than the median.
- Reading a network path from a box plot: the hop where the boxes rise is where the delay enters.
