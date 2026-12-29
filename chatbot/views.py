
import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from chatbot.nlp_engine import get_chatbot_response


# Display chatbot webpage
def chat_page(request):
    return render(
        request,
        'chatbot/chat.html'
    )


# Chatbot API
@csrf_exempt
@require_POST
def chat_api(request):

    try:
        # Read JSON request
        data = json.loads(request.body)

        # Get user message
        message = data.get('message', '')

        # Validate message
        if not isinstance(message, str) or not message.strip():
            return JsonResponse(
                {
                    'success': False,
                    'error': 'Please enter a message.'
                },
                status=400
            )

        # Get NLP chatbot response
        response = get_chatbot_response(message)

        # Return response
        return JsonResponse(
            {
                'success': True,
                'message': message,
                'response': response
            }
        )

    except json.JSONDecodeError:
        return JsonResponse(
            {
                'success': False,
                'error': 'Invalid JSON request.'
            },
            status=400
        )

    except Exception:
        return JsonResponse(
            {
                'success': False,
                'error': 'Something went wrong. Please try again.'
            },
            status=500
        )
