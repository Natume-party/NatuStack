"""Conformance and boundary tests. All default fixtures are synthetic."""
from dataclasses import asdict
import json
import sys
import time
import unittest
from unittest.mock import patch

from examples import external_module
from examples.run_framework import synthetic_service
from modules import service_health, system_status
from natustack.contracts import CONTRACT_VERSION, Capability, Field, Manifest, matches
from natustack.core import Core, OwnerPolicy
from natustack.sdk import Module, ModuleUnavailable

CAP = "test.status.read"
MODULE = "test.status"


def module(handler, *, cap=CAP, name=MODULE, version=CONTRACT_VERSION):
    spec = Capability(cap, outputs=(Field("status", "enum", ("ok",)),))
    return Module(Manifest(name, "0.1.0", version, (spec,)), {cap: handler})


class ContractTests(unittest.TestCase):
    def test_reject_write(self):
        with self.assertRaises(ValueError):
            Capability(CAP, effect="write")

    def test_bad_ids_and_versions(self):
        for bad in ("", "test", "test.*", "Test.status", "test.status?secret"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                Capability(bad)
        with self.assertRaises(ValueError):
            Manifest(MODULE, "release", "1", (Capability(CAP),))

    def test_duplicate_fields_and_capabilities(self):
        f = Field("status", "enum", ("ok",))
        with self.assertRaises(ValueError):
            Capability(CAP, outputs=(f, f))
        with self.assertRaises(ValueError):
            Manifest(MODULE, "0.1.0", "1", (Capability(CAP), Capability(CAP)))

    def test_strict_shape(self):
        f = (Field("n", "integer", minimum=0, maximum=4),)
        for bad in (None, [], {"n": True}, {"n": 5}, {"n": 1.0}, {"n": 1, "extra": 2}, {}):
            self.assertFalse(matches(f, bad))
        self.assertTrue(matches(f, {"n": 4}))

    def test_bounded_enum_and_field_limit(self):
        with self.assertRaises(ValueError):
            Field("status", "enum", ("a", "a"))
        with self.assertRaises(ValueError):
            Field("status", "enum", ("x" * 65,))
        with self.assertRaises(ValueError):
            Capability(CAP, outputs=tuple(Field("f" + str(i), "boolean") for i in range(17)))

    def test_handler_mismatch_and_immutable_mapping(self):
        manifest = Manifest(MODULE, "0.1.0", "1", (Capability(CAP),))
        with self.assertRaises(ValueError):
            Module(manifest, {})
        handlers = {CAP: lambda p, c: {}}
        m = Module(manifest, handlers)
        handlers.clear()
        self.assertIn(CAP, m.handlers)
        with self.assertRaises(TypeError):
            m.handlers[CAP] = None


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.policy = OwnerPolicy()
        self.core = Core(self.policy)
        self.calls = 0

        def read(_params, _ctx):
            self.calls += 1
            return {"status": "ok"}

        self.core.register(module(read))
        self.token = self.policy.grant((CAP,))

    def test_success_and_receipt(self):
        result = self.core.invoke(self.token, CAP, {})
        self.assertEqual(result.data, {"status": "ok"})
        self.assertEqual(result.receipt.outcome, "success")
        self.assertEqual(result.receipt.capability_id, CAP)
        self.assertEqual(result.receipt.contract_version, "1")
        self.assertEqual(len(result.receipt.request_id), 32)
        self.assertEqual(self.calls, 1)
        self.assertNotEqual(result.receipt.request_id,
                            self.core.invoke(self.token, CAP, {}).receipt.request_id)

    def test_unauthorized_no_dispatch_or_leak(self):
        for bad in (None, "", "wrong", self.policy.grant(("other.capability",))):
            result = self.core.invoke(bad, CAP, {})
            self.assertEqual(result.receipt.outcome, "denied")
            self.assertIsNone(result.receipt.capability_id)
            self.assertIsNone(result.receipt.module_id)
            self.assertIsNone(result.data)
        self.assertEqual(self.calls, 0)

    def test_discovery_scoped(self):
        self.assertEqual([x.capability.id for x in self.core.discover(self.token)], [CAP])
        self.assertEqual(self.core.discover("bad"), ())
        self.assertEqual(self.core.discover(self.policy.grant(("other.capability",))), ())

    def test_invalid_input_no_dispatch(self):
        for bad in (None, [], {"extra": 1}):
            self.assertEqual(self.core.invoke(self.token, CAP, bad).receipt.outcome, "invalid_input")
        self.assertEqual(self.calls, 0)

    def test_unknown_capability_unregistered(self):
        token = self.policy.grant(("test.unknown",))
        self.assertEqual(self.core.invoke(token, "test.unknown", {}).receipt.outcome,
                         "unknown_capability")
        self.assertEqual(self.core.invoke(self.token, "test.unknown", {}).receipt.outcome, "denied")
        self.assertEqual(self.calls, 0)

    def test_version_and_duplicate_registration_atomic(self):
        with self.assertRaises(ValueError):
            self.core.register(module(lambda p, c: {}, version="2", name="other.module"))
        with self.assertRaises(ValueError):
            self.core.register(module(lambda p, c: {}, cap="other.capability"))
        with self.assertRaises(ValueError):
            self.core.register(module(lambda p, c: {}, name="other.module"))
        self.assertEqual(len(self.core.discover(self.token)), 1)
        self.assertEqual(self.core.invoke(self.token, CAP, {}).receipt.outcome, "success")

    def test_disable_enable_unregister_and_regrant(self):
        self.core.disable(MODULE)
        self.assertEqual(self.core.discover(self.token), ())
        self.assertEqual(self.core.invoke(self.token, CAP, {}).receipt.outcome, "disabled")
        self.assertEqual(self.calls, 0)
        self.core.enable(MODULE)
        self.assertEqual(self.core.invoke(self.token, CAP, {}).receipt.outcome, "success")
        self.core.unregister(MODULE)
        self.assertEqual(self.core.discover(self.token), ())
        self.core.register(module(lambda p, c: {"status": "ok"}))
        self.assertEqual(self.core.invoke(self.token, CAP, {}).receipt.outcome, "denied")
        self.assertEqual(self.core.invoke(self.policy.grant((CAP,)), CAP, {}).receipt.outcome, "success")

    def test_expiry_and_revocation(self):
        expired = self.policy.grant((CAP,), ttl_seconds=.001)
        time.sleep(.01)
        self.assertEqual(self.core.invoke(expired, CAP, {}).receipt.outcome, "denied")
        self.policy.revoke(self.token)
        self.assertEqual(self.core.invoke(self.token, CAP, {}).receipt.outcome, "denied")
        self.assertEqual(self.calls, 0)

    def test_invalid_grants_and_deadlines(self):
        for invalid in ([], ["*"], ["bad"], ["x.y"] * 33):
            with self.assertRaises(ValueError):
                self.policy.grant(invalid)
        for invalid in (0, -1, 601, float("inf"), float("nan"), True):
            with self.assertRaises(ValueError):
                self.policy.grant((CAP,), ttl_seconds=invalid)
        for invalid in (0, 6, True, float("nan")):
            with self.assertRaises(ValueError):
                Core(self.policy, timeout_seconds=invalid)

    def test_invalid_output_is_not_returned(self):
        self.core.unregister(MODULE)
        self.core.register(module(lambda p, c: {"status": "ok", "secret": "DO_NOT_EXPORT"}))
        token = self.policy.grant((CAP,))
        result = self.core.invoke(token, CAP, {})
        self.assertEqual(result.receipt.outcome, "invalid_output")
        self.assertIsNone(result.data)
        self.assertNotIn("DO_NOT_EXPORT", json.dumps(asdict(result)))

    def test_exception_and_unavailable_safe(self):
        for exception, expected in ((ValueError("DO_NOT_EXPORT"), "failed"),
                                    (ModuleUnavailable("DO_NOT_EXPORT"), "unavailable"),
                                    (TimeoutError("DO_NOT_EXPORT"), "timeout")):
            self.core.unregister(MODULE)

            def fail(_params, _ctx):
                raise exception

            self.core.register(module(fail))
            result = self.core.invoke(self.policy.grant((CAP,)), CAP, {})
            self.assertEqual(result.receipt.outcome, expected)
            self.assertIsNone(result.data)
            self.assertNotIn("DO_NOT_EXPORT", json.dumps(asdict(result)))

    def test_cooperative_overrun(self):
        def slow(_params, context):
            time.sleep(.03)
            return {"status": "ok"}

        core = Core(self.policy, timeout_seconds=.005)
        core.register(module(slow))
        outcome = core.invoke(self.token, CAP, {})
        self.assertEqual(outcome.receipt.outcome, "timeout")
        self.assertIsNone(outcome.data)
        self.assertGreaterEqual(outcome.receipt.elapsed_ms, 5)


class ReferenceTests(unittest.TestCase):
    def test_actual_loopback_service_failure_recovery_cleanup(self):
        policy = OwnerPolicy()
        core = Core(policy)
        token = policy.grant((service_health.CAPABILITY,))
        with synthetic_service() as (port, marker):
            directory = marker.parent
            core.register(service_health.build(port))
            self.assertEqual(core.invoke(token, service_health.CAPABILITY, {}).data,
                             {"status": "healthy"})
            marker.write_bytes(b"incorrect")
            self.assertEqual(core.invoke(token, service_health.CAPABILITY, {}).receipt.outcome,
                             "unavailable")
            marker.write_bytes(service_health.MARKER)
            self.assertEqual(core.invoke(token, service_health.CAPABILITY, {}).receipt.outcome, "success")
        self.assertFalse(directory.exists())
        self.assertEqual(core.invoke(token, service_health.CAPABILITY, {}).receipt.outcome,
                         "unavailable")

    def test_service_port_restriction(self):
        for port in (0, -1, 65536, True, "1234"):
            with self.assertRaises(ValueError):
                service_health.build(port)

    def test_system_fixture_does_not_read_host(self):
        policy = OwnerPolicy()
        core = Core(policy)
        core.register(system_status.build())
        with patch("modules.system_status.os.cpu_count", side_effect=AssertionError("host read")):
            result = core.invoke(policy.grant((system_status.CAPABILITY,)), system_status.CAPABILITY, {})
        self.assertEqual(result.data, {"source": "fixture", "cpu_band": "5-16"})

    @unittest.skipUnless(sys.platform == "linux", "explicit Linux-only module")
    def test_system_status_local_opt_in_and_minimal_result(self):
        policy = OwnerPolicy()
        core = Core(policy)
        core.register(system_status.build(local=True))
        token = policy.grant((system_status.CAPABILITY,))
        result = core.invoke(token, system_status.CAPABILITY, {})
        self.assertEqual(result.receipt.outcome, "success")
        self.assertEqual(set(result.data), {"source", "cpu_band"})
        self.assertEqual(result.data["source"], "local")
        self.assertIn(result.data["cpu_band"], system_status.BANDS)

    def test_external_module_no_core_changes_and_validated_input(self):
        policy = OwnerPolicy()
        core = Core(policy)
        core.register(system_status.build())
        core.register(external_module.build())
        token = policy.grant((external_module.CAPABILITY,))
        self.assertEqual(len(core.discover(token)), 1)
        self.assertEqual(core.invoke(token, external_module.CAPABILITY, {"celsius": 20}).data,
                         {"value": 340})
        self.assertEqual(core.invoke(token, external_module.CAPABILITY, {"celsius": -40}).data,
                         {"value": -200})
        self.assertEqual(core.invoke(token, external_module.CAPABILITY, {"celsius": 101}).receipt.outcome,
                         "invalid_input")
        core.unregister("example.converter")
        self.assertEqual(core.invoke(token, external_module.CAPABILITY, {"celsius": 20}).receipt.outcome,
                         "denied")


if __name__ == "__main__":
    unittest.main()
