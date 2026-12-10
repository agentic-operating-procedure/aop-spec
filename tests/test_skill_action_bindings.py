import unittest

from validation.validate import Diagnostics, normative_checks


def specimen(skills, steps, permitted):
    return {
        "aop": "test/procedure",
        "constraints": {"permitted_actions": permitted},
        "capabilities": {"skills": skills},
        "structure": {
            "variants": [{"id": "VAR-001", "frequency": 1.0, "steps": steps, "decision_rules": []}],
            "exception_edges": [],
        },
        "authority": {"default_authority_class": "autonomous"},
        "context": {"elements": []},
        "governance": {"accountable_owner": "owner"},
        "assurance": {"case_record": {"fields": []}},
    }


class SkillActionBindingTests(unittest.TestCase):
    def diagnostics(self, doc):
        diag = Diagnostics()
        normative_checks(doc, diag)
        return diag.errors

    def test_complete_binding_is_valid(self):
        doc = specimen(
            [{"id": "ran/SK-VALIDATE@v1.0.0", "credential_class": "read", "actions": ["validate-alarm"]}],
            ["validate-alarm"],
            ["validate-alarm"],
        )
        self.assertFalse([e for e in self.diagnostics(doc) if "NM-CAP-5" in e])

    def test_binding_must_be_in_permitted_set(self):
        doc = specimen(
            [{"id": "ran/SK-VALIDATE@v1.0.0", "credential_class": "read", "actions": ["dispatch-field-crew"]}],
            ["dispatch-field-crew"],
            ["validate-alarm"],
        )
        self.assertTrue(any("outside permitted_actions" in e for e in self.diagnostics(doc)))

    def test_every_variant_action_must_have_a_binding(self):
        doc = specimen(
            [{"id": "ran/SK-VALIDATE@v1.0.0", "credential_class": "read", "actions": ["validate-alarm"]}],
            ["validate-alarm", "classify-anomaly"],
            ["validate-alarm", "classify-anomaly"],
        )
        self.assertTrue(any("has no skill binding" in e for e in self.diagnostics(doc)))

    def test_legacy_documents_without_action_bindings_remain_valid(self):
        doc = specimen(
            [{"id": "ran/SK-VALIDATE@v1.0.0", "credential_class": "read"}],
            ["validate-alarm"],
            ["validate-alarm"],
        )
        self.assertFalse([e for e in self.diagnostics(doc) if "NM-CAP-5" in e])


if __name__ == "__main__":
    unittest.main()
