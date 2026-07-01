"""Tests for the OS overview simulator."""

import unittest

from main import InvalidSyscall, Kernel, Mode, ProcessState, ProtectionFault, SimpleOS


class TestSimpleOS(unittest.TestCase):
    def test_full_run_exits_with_code(self) -> None:
        os = SimpleOS()
        os.load(
            "init",
            [
                ("SYSCALL", "print", "hello"),
                ("SYSCALL", "exit", 42),
            ],
        )
        code = os.run()
        self.assertEqual(code, 42)
        self.assertEqual(os.kernel.output, ["hello"])
        self.assertEqual(os.kernel.syscall_count, 2)
        self.assertGreaterEqual(os.kernel.mode_switches, 1)

    def test_process_without_exit_terminates(self) -> None:
        os = SimpleOS()
        os.load("short", [("COMPUTE",), ("COMPUTE",)])
        code = os.run()
        self.assertIsNone(code)
        self.assertEqual(os.kernel.current.state, ProcessState.TERMINATED)

    def test_invalid_syscall_raises(self) -> None:
        os = SimpleOS()
        os.load("bad", [("SYSCALL", "unknown")])
        with self.assertRaises(InvalidSyscall):
            os.run()

    def test_user_mode_kernel_memory_access_raises(self) -> None:
        os = SimpleOS()
        os.load("evil", [("COMPUTE", Kernel.KERNEL_MEMORY_BASE)])
        with self.assertRaises(ProtectionFault):
            os.run()

    def test_timer_interrupt_toggles_mode(self) -> None:
        os = SimpleOS()
        os.load("idle", [])
        before = os.kernel.interrupt_count
        os.kernel.timer_interrupt()
        self.assertEqual(os.kernel.interrupt_count, before + 1)
        self.assertEqual(os.kernel.mode, Mode.USER)

    def test_unique_pids_and_dispatch_state(self) -> None:
        os = SimpleOS()
        p1 = os.kernel.load_process("a", [])
        p2 = os.kernel.load_process("b", [])
        self.assertNotEqual(p1.pid, p2.pid)
        self.assertEqual(p2.state, ProcessState.RUNNING)
        self.assertEqual(p1.state, ProcessState.READY)


if __name__ == "__main__":
    unittest.main()
