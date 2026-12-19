"""Check that PyTorch can see and use the GPUs.

Run:  uv run python scripts/check_gpu.py
"""

import time

import torch


def main() -> None:
    print(f"PyTorch {torch.__version__}, built for CUDA {torch.version.cuda}")
    print(f"Compiled GPU architectures: {torch.cuda.get_arch_list()}")

    if not torch.cuda.is_available():
        raise SystemExit("No GPU visible. Check the driver with `nvidia-smi`.")

    for i in range(torch.cuda.device_count()):
        props = torch.cuda.get_device_properties(i)
        print(
            f"GPU {i}: {props.name}, {props.total_memory / 1024**3:.0f} GiB, "
            f"compute capability {props.major}.{props.minor}"
        )

    # A quick matrix multiply: fp32 vs fp16. V100 Tensor Cores only speed up fp16.
    n = 8192
    for dtype in (torch.float32, torch.float16):
        a = torch.randn(n, n, device="cuda", dtype=dtype)
        b = torch.randn(n, n, device="cuda", dtype=dtype)
        torch.matmul(a, b)  # warm-up
        torch.cuda.synchronize()
        start = time.perf_counter()
        for _ in range(10):
            torch.matmul(a, b)
        torch.cuda.synchronize()
        seconds = (time.perf_counter() - start) / 10
        tflops = 2 * n**3 / seconds / 1e12
        print(f"{dtype!s:15} matmul: {tflops:5.1f} TFLOPS")


if __name__ == "__main__":
    main()
