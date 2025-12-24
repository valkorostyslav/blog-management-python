from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


class ResourceNotFoundException(Exception):
    def __init__(self, resource_name, field_name, field_value):
        self.resource_name = resource_name
        self.field_name = field_name
        self.field_value = field_value
        super().__init__(f"{resource_name} not found with {field_name}: {field_value}")


class BlogAPIException(Exception):
    def __init__(self, status_code, message):
        self.status_code = status_code
        self.message = message
        super().__init__(message)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if isinstance(exc, ResourceNotFoundException):
        return Response(
            {
                "timestamp": None,
                "message": str(exc),
                "details": f"{exc.resource_name} not found with {exc.field_name}: {exc.field_value}",
            },
            status=status.HTTP_404_NOT_FOUND,
        )

    if isinstance(exc, BlogAPIException):
        return Response(
            {"timestamp": None, "message": exc.message, "details": exc.message},
            status=exc.status_code,
        )

    if response is not None:
        custom_response = {"timestamp": None, "message": "Error occurred", "details": response.data}
        response.data = custom_response

    return response
