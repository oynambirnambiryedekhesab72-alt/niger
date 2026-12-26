"""Alt ajan dağıtım mantığı (kütüphaneden bağımsız)."""
import asyncio

MAX_TASKS = 5
MAX_CHARS = 20_000


async def run_agents(tasks, generate, context="", concurrency=3, timeout=120):
    """Her görevi ayrı bir alt ajana verir; sonuçları sırayla döndürür."""
    if not tasks or len(tasks) > MAX_TASKS:
        raise ValueError(f"1-{MAX_TASKS} görev verin.")
    if any(not t.strip() for t in tasks):
        raise ValueError("Boş görev olamaz.")
    if len(context) + sum(map(len, tasks)) > MAX_CHARS:
        raise ValueError("Girdi çok uzun.")

    limit = asyncio.Semaphore(concurrency)

    async def one(task):
        prompt = f"Bağlam:\n{context}\n\nGörev:\n{task}" if context else task
        async with limit:
            try:
                text = await asyncio.wait_for(generate(prompt), timeout)
            except asyncio.TimeoutError:
                return {"task": task, "ok": False, "error": "Zaman aşımı"}
            except Exception as e:
                return {"task": task, "ok": False, "error": type(e).__name__}
        if not text:
            return {"task": task, "ok": False, "error": "Boş yanıt"}
        return {"task": task, "ok": True, "result": text}

    return await asyncio.gather(*(one(t) for t in tasks))
