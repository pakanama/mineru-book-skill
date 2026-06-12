import os
import time
from mineru import MinerU
from .config import MINERU_TOKEN, MINERU_POLL_INTERVAL, MINERU_POLL_MAX_INTERVAL, MINERU_TIMEOUT


def process_file(file_path: str, output_dir: str) -> str:
    """处理单个PDF：上传→轮询→保存markdown，返回保存的文件路径"""
    filename = os.path.basename(file_path)
    client = MinerU(MINERU_TOKEN)

    print(f"  Submitting: {filename}")
    batch_id = client.submit(file_path)
    print(f"  Batch ID: {batch_id}")

    interval = MINERU_POLL_INTERVAL
    start = time.time()

    while True:
        elapsed = time.time() - start
        if elapsed > MINERU_TIMEOUT:
            raise TimeoutError(f"Task {batch_id} timed out after {MINERU_TIMEOUT}s")

        try:
            results = client.get_batch(batch_id)
        except Exception as e:
            print(f"  Poll error: {e}, retrying...")
            time.sleep(10)
            continue

        if not results:
            print(f"  [{int(elapsed)}s] Waiting...")
            time.sleep(interval)
            interval = min(interval * 1.5, MINERU_POLL_MAX_INTERVAL)
            continue

        result = results[0]

        if result.state == "done":
            print(f"  [{int(elapsed)}s] Task completed")
            os.makedirs(output_dir, exist_ok=True)
            md_path = os.path.join(output_dir, "full.md")
            with open(md_path, "w", encoding="utf-8") as f:
                f.write(result.markdown)
            print(f"  Markdown saved: {md_path} ({len(result.markdown):,} chars)")
            return md_path

        elif result.state == "failed":
            raise RuntimeError(f"Task failed: {getattr(result, 'err_msg', 'unknown')}")

        print(f"  [{int(elapsed)}s] State: {result.state}, waiting...")
        time.sleep(interval)
        interval = min(interval * 1.5, MINERU_POLL_MAX_INTERVAL)
