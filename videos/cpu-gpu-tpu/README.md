# Same AI, CPU vs GPU: the speed test from the video

The script and the measured times behind the Agent 7 video "Same AI, CPU vs GPU: 8x or 45x? And what's a TPU?"

## Run it yourself

You need [llama.cpp](https://github.com/ggml-org/llama.cpp) with its `llama-server`, a chat model as a `.gguf` file that fits in your graphics card's memory, and Python 3.9 or newer.

```console
curl -L https://www.gutenberg.org/cache/epub/11/pg11.txt -o alice.txt
python3 bench.py --server /path/to/llama-server --model /path/to/model.gguf --threads 6
```

Set `--threads` to your number of CPU cores. The last line gives your two numbers: `Writing: __x   Reading: __x`. The CPU part takes a few minutes. The CPU run hides an NVIDIA card; with another make of card, use a CPU-only build of llama.cpp and `--only cpu` for that half.

## What the video measured (2026-12-29)

- Machine: AMD Ryzen 5 3600 (6 cores, 32 GB DDR4-3200, two channels), GeForce RTX 5060 Ti 16 GB, Linux.
- Model: Qwen3.6-35B-A3B, file `UD-IQ3_XXS` (13.2 GB). It fits on the card completely.
- llama.cpp commit 6d8a888, with the CPU part compiled for this processor.
- Settings: temperature 0, thinking off, prompt cache off, one warm-up request first, three repeats.
- Long text: chapter 1 of Alice's Adventures in Wonderland, Project Gutenberg eBook 11 (2,186 words; 2,954 tokens with the question).

| Run | First text after | Finished after | Writing, tokens/s |
|---|---|---|---|
| GPU, short question | 0.09 to 0.13 s | 1.84 to 1.88 s (197 tokens) | 111.9 to 112.0 |
| CPU, short question | 0.86 to 1.09 s | 17.6 to 18.5 s (232 tokens) | 13.3 to 13.8 |
| GPU, chapter | 0.99 s | 1.98 to 1.99 s (110 tokens) | 109.5 to 110.0 |
| CPU, chapter | 45.2 to 46.0 s | 55.4 to 56.2 s (132 tokens) | 12.8 to 12.9 |

So the card wrote about 8 times faster, and started to answer after a long text about 45 times sooner.

`measured/` holds every piece of text with the second it arrived. `cpu-t6.json` is the CPU run in the video (6 threads); `cpu-t12.json` is the same with 12 threads, which wrote more slowly. These files come from an earlier version of `bench.py` with the same questions and settings; since then only the paths became options and the summary was added.

Limits: one machine, one model, three repeats. The two chips word their answers a little differently, so compare the speeds and not only the finish times. No TPU was tested.
