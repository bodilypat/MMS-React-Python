# Medical Management System
# Medical Records handle requests and coordinate operations.
# backend/app/controllers/medical_record_controller.py

class MedicalRecordController:
	"""Validate medical-record request data and delegate work to a service.

	Each handler returns a ``(body, HTTP status)`` pair so it can be adapted
	to the web framework used by the application.
	"""

	def __init__(self, medical_record_service):
		self.medical_record_service = medical_record_service

	@staticmethod
	def _response(message, status, data=None):
		body = {"message": message}
		if data is not None:
			body["data"] = data
		return body, status

	def list_records(self):
		records = self.medical_record_service.get_all_records()
		return self._response("Medical records retrieved.", 200, records)

	def get_record(self, record_id):
		if record_id is None:
			return self._response("A record ID is required.", 400)

		record = self.medical_record_service.get_record_by_id(record_id)
		if record is None:
			return self._response("Medical record not found.", 404)
		return self._response("Medical record retrieved.", 200, record)

	def create_record(self, payload):
		if not isinstance(payload, dict) or not payload:
			return self._response("A non-empty record payload is required.", 400)

		record = self.medical_record_service.create_record(payload)
		return self._response("Medical record created.", 201, record)

	def update_record(self, record_id, payload):
		if record_id is None:
			return self._response("A record ID is required.", 400)
		if not isinstance(payload, dict) or not payload:
			return self._response("A non-empty record payload is required.", 400)

		record = self.medical_record_service.update_record(record_id, payload)
		if record is None:
			return self._response("Medical record not found.", 404)
		return self._response("Medical record updated.", 200, record)

	def delete_record(self, record_id):
		if record_id is None:
			return self._response("A record ID is required.", 400)

		deleted = self.medical_record_service.delete_record(record_id)
		if not deleted:
			return self._response("Medical record not found.", 404)
		return self._response("Medical record deleted.", 200)