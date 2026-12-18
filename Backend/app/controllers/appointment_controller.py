# Medical Management System
# Appointments handle requests and coordinate operations 
# backend/app/controllers/appointment_controller.py

class AppointmentController:
	"""Handle appointment requests through an injected appointment service.

	Service methods are expected to be ``list_appointments(filters)``,
	``get_appointment(appointment_id)``, ``create_appointment(data)``,
	``update_appointment(appointment_id, data)``, and
	``delete_appointment(appointment_id)``.
	"""

	def __init__(self, appointment_service):
		self.appointment_service = appointment_service

	@staticmethod
	def _response(data, status_code=200):
		return {"data": data}, status_code

	@staticmethod
	def _error(message, status_code):
		return {"error": message}, status_code

	def list_appointments(self, filters=None):
		try:
			appointments = self.appointment_service.list_appointments(filters or {})
			return self._response(appointments)
		except Exception:
			return self._error("Unable to retrieve appointments", 500)

	def get_appointment(self, appointment_id):
		try:
			appointment = self.appointment_service.get_appointment(appointment_id)
			if appointment is None:
				return self._error("Appointment not found", 404)
			return self._response(appointment)
		except Exception:
			return self._error("Unable to retrieve appointment", 500)

	def create_appointment(self, data):
		if not isinstance(data, dict) or not data:
			return self._error("Appointment data is required", 400)
		try:
			appointment = self.appointment_service.create_appointment(data)
			return self._response(appointment, 201)
		except ValueError as error:
			return self._error(str(error), 400)
		except Exception:
			return self._error("Unable to create appointment", 500)

	def update_appointment(self, appointment_id, data):
		if not isinstance(data, dict) or not data:
			return self._error("Appointment data is required", 400)
		try:
			appointment = self.appointment_service.update_appointment(
				appointment_id, data
			)
			if appointment is None:
				return self._error("Appointment not found", 404)
			return self._response(appointment)
		except ValueError as error:
			return self._error(str(error), 400)
		except Exception:
			return self._error("Unable to update appointment", 500)

	def delete_appointment(self, appointment_id):
		try:
			deleted = self.appointment_service.delete_appointment(appointment_id)
			if not deleted:
				return self._error("Appointment not found", 404)
			return self._response({"message": "Appointment deleted"})
		except Exception:
			return self._error("Unable to delete appointment", 500)

