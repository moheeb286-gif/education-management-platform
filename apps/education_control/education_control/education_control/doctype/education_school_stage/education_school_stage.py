import frappe
from frappe.model.document import Document

class EducationSchoolStage(Document):
    def validate(self):
        if frappe.db.exists("Education School Stage", {
            "school": self.school, "stage": self.stage, "name": ["!=", self.name or ""]
        }):
            frappe.throw("This stage is already assigned to the school.")
        if not frappe.db.get_value("Education Stage", self.stage, "enabled"):
            frappe.throw("A disabled central stage cannot be assigned to a school.")
        if self.valid_from and self.valid_to and self.valid_from > self.valid_to:
            frappe.throw("Valid From cannot be after Valid To.")


def on_doctype_update():
    frappe.db.add_unique("Education School Stage", ["school", "stage"])
