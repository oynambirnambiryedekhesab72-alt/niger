import asyncio
import unittest

from core import run_agents


class T(unittest.IsolatedAsyncioTestCase):
    async def test_order_context_and_limit(self):
        active = peak = 0

        async def gen(p):
            nonlocal active, peak
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(0.01)
            active -= 1
            return p

        r = await run_agents(list("abcde"), gen, context="X", concurrency=2)
        self.assertEqual([i["task"] for i in r], list("abcde"))
        self.assertIn("X", r[0]["result"])
        self.assertEqual(peak, 2)

    async def test_failures_are_isolated(self):
        async def gen(p):
            if p == "hata":
                raise RuntimeError("gizli")
            if p == "yavas":
                await asyncio.sleep(1)
            return "" if p == "bos" else "tamam"

        r = await run_agents(["ok", "hata", "yavas", "bos"], gen, timeout=0.05)
        self.assertEqual([i["ok"] for i in r], [True, False, False, False])
        self.assertEqual(r[1]["error"], "RuntimeError")

    async def test_invalid_input(self):
        async def gen(p):
            return p

        for bad in ([], ["a"] * 6, [" "], ["a" * 20_001]):
            with self.assertRaises(ValueError):
                await run_agents(bad, gen)


unittest.main()
