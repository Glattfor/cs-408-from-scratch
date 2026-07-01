"""Tests for the processes and threads simulator."""

import unittest

from main import (
    Process,
    ProcessControlBlock,
    ProcessState,
    Scheduler,
    ThreadControlBlock,
    ThreadState,
    ThreadingModelSimulator,
)


class TestProcessAndPCB(unittest.TestCase):
    def test_pcb_initial_state(self) -> None:
        p = Process(pid=1, name="init")
        self.assertEqual(p.pcb.pid, 1)
        self.assertEqual(p.pcb.name, "init")
        self.assertEqual(p.state, ProcessState.NEW)
        self.assertEqual(len(p.threads()), 1)

    def test_create_thread_increments_tid(self) -> None:
        p = Process(pid=2, name="browser")
        t1 = p.threads()[0]
        t2 = p.create_thread()
        t3 = p.create_thread()
        self.assertEqual(t1.tid, 1)
        self.assertEqual(t2.tid, 2)
        self.assertEqual(t3.tid, 3)
        self.assertEqual(len(p.threads()), 3)

    def test_threads_share_process_resources(self) -> None:
        p = Process(pid=3, name="server", open_files=["log.txt", "db.sock"])
        p.create_thread()
        for t in p.threads():
            self.assertEqual(t.owner_pid, p.pid)
        self.assertEqual(p.pcb.open_files, ["log.txt", "db.sock"])
        self.assertEqual(p.pcb.memory_limit, 1024)

    def test_clone_pcb_copies_state_but_fresh_threads(self) -> None:
        parent = Process(pid=4, name="parent", program=("COMPUTE", "EXIT"))
        parent.pcb.registers = {"rax": 42}
        parent.create_thread()
        child = parent.clone_pcb(new_pid=5)
        self.assertEqual(child.pcb.parent_pid, 4)
        self.assertEqual(child.pcb.registers["rax"], 42)
        self.assertEqual(len(child.threads()), 1)
        # The child TCB is a separate object even if both start with tid 1.
        self.assertIsNot(child.threads()[0], parent.threads()[0])
        self.assertIsNot(child.threads()[0], parent.threads()[1])


class TestScheduler(unittest.TestCase):
    def test_admit_moves_to_ready(self) -> None:
        p = Process(pid=10, name="p")
        sched = Scheduler()
        sched.admit(p)
        self.assertEqual(p.state, ProcessState.READY)
        self.assertEqual(len(sched.ready_queue), 1)

    def test_dispatch_and_context_switch(self) -> None:
        sched = Scheduler()
        p = Process(pid=11, name="p", program=("COMPUTE", "EXIT"))
        sched.admit(p)
        sched.dispatch()
        self.assertEqual(p.state, ProcessState.RUNNING)
        self.assertEqual(sched.context_switch_count, 1)
        self.assertEqual(p.pcb.context_switches, 1)

    def test_round_robin_runs_to_completion(self) -> None:
        sched = Scheduler()
        a = Process(pid=12, name="A", program=("COMPUTE",))
        b = Process(pid=13, name="B", program=("COMPUTE",))
        sched.admit(a)
        sched.admit(b)
        sched.run_round_robin()
        self.assertEqual(a.state, ProcessState.TERMINATED)
        self.assertEqual(b.state, ProcessState.TERMINATED)
        self.assertEqual(a.pcb.cpu_time, 1)
        self.assertEqual(b.pcb.cpu_time, 1)
        self.assertGreaterEqual(sched.context_switch_count, 1)

    def test_io_block_and_unblock(self) -> None:
        sched = Scheduler()
        p = Process(pid=14, name="p", program=("IO", "COMPUTE", "EXIT"))
        sched.admit(p)
        sched.dispatch()
        sched.tick()  # IO -> block
        self.assertEqual(p.state, ProcessState.WAITING)
        self.assertIsNone(sched.current_process)
        sched.unblock(p)
        self.assertEqual(p.state, ProcessState.READY)
        self.assertIn(p, sched.ready_queue)

    def test_yield_requeues_process(self) -> None:
        sched = Scheduler()
        p = Process(pid=15, name="p", program=("YIELD", "EXIT"))
        sched.admit(p)
        sched.dispatch()
        sched.tick()  # YIELD
        self.assertEqual(p.state, ProcessState.READY)
        self.assertIn(p, sched.ready_queue)

    def test_empty_ready_queue_dispatch_returns_none(self) -> None:
        sched = Scheduler()
        self.assertIsNone(sched.dispatch())


class TestThreadingModels(unittest.TestCase):
    def test_many_to_one_blocks_all(self) -> None:
        sim = ThreadingModelSimulator("many-to-one", num_user_threads=3)
        stalled = sim.blocking_impact("U0")
        self.assertEqual(set(stalled), {"U1", "U2"})

    def test_one_to_one_blocks_none(self) -> None:
        sim = ThreadingModelSimulator("one-to-one", num_user_threads=3)
        self.assertEqual(sim.blocking_impact("U1"), [])
        self.assertEqual(len(sim.kernel_threads), 3)

    def test_many_to_many_blocks_same_kernel_thread(self) -> None:
        sim = ThreadingModelSimulator("many-to-many", num_user_threads=4)
        # 4 user threads over 2 kernel threads; U1 maps to K1.
        stalled = sim.blocking_impact("U1")
        self.assertIn("U3", stalled)
        self.assertNotIn("U0", stalled)
        self.assertNotIn("U2", stalled)

    def test_unknown_model_raises(self) -> None:
        with self.assertRaises(ValueError):
            ThreadingModelSimulator("green-threads", num_user_threads=2)


if __name__ == "__main__":
    unittest.main()
