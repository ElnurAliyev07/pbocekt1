"""
Utility classes for Package API
"""
from rest_framework.response import Response


class ErrorResponse:
    """Standard error response formatter"""
    
    @staticmethod
    def validation_error(details: dict) -> Response:
        """
        Return validation error response
        
        Args:
            details: Dictionary of validation errors
            
        Returns:
            Response with 400 status
        """
        return Response({
            "error": "Validation failed",
            "details": details
        }, status=400)
    
    @staticmethod
    def not_found(message: str = "Paket tapılmadı") -> Response:
        """
        Return not found error response
        
        Args:
            message: Error message
            
        Returns:
            Response with 404 status
        """
        return Response({
            "error": message,
            "status": 404
        }, status=404)
    
    @staticmethod
    def server_error(message: str = "Daxili server xətası") -> Response:
        """
        Return server error response
        
        Args:
            message: Error message
            
        Returns:
            Response with 500 status
        """
        return Response({
            "error": message,
            "message": "Xahiş edirik bir az sonra yenidən cəhd edin"
        }, status=500)


class AIServiceException(Exception):
    """Custom exception for AI service errors"""
    pass
