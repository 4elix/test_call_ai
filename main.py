"""
Код который в теории должен соединять LLM с клиентом и вести диалог.

Тут будет пример с Twilio на Flask
"""

from flask import Flask, request, Response
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse, Gather

app = Flask('test')

TWILIO_ACCOUNT_SID  = ""
TWILIO_AUTH_TOKEN   = ""
TWILIO_PHONE_NUMBER = ""

client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)


# Часть 1: Сайт отправляет номер и делаем исходящий звонок
@app.route("/call", methods=["POST"])
def make_call():
    customer_phone = request.json.get("phone")  # получаем номер телефона

    call = client.calls.create(
        to=customer_phone,
        from_=TWILIO_PHONE_NUMBER,
        url="https://домен.com/voice-handler",  # Twilio будет слушать этот URL-адрес
    )

    return {"status": "calling", "call_sid": call.sid}


# Часть 2: Twilio звонит клиенту и запрашивает этот endpoint что говорить
@app.route("/voice-handler", methods=["POST"])
def voice_handler():
    response = VoiceResponse()

    # Gather -> слушает что говорит клиент и отправляет на /process-speech
    gather = Gather(
        input="speech",
        action="/process-speech",
        language="ru-RU",  # или uz-UZ если нужен узбекский
        speech_timeout="auto",
    )
    gather.say("Здравствуйте! Чем могу помочь?", language="ru-RU")
    response.append(gather)

    return Response(str(response), mimetype="text/xml")


# Часть 3: Получаем распознанную речь -> отправляем в LLM -> отвечаем клиенту
@app.route("/process-speech", methods=["POST"])
def process_speech():
    user_speech = request.form.get("SpeechResult", "")  # текст того что сказал клиент

    # Отправляем в LLM
    ai_response = llm_function(user_speech)

    response = VoiceResponse()

    # Снова слушаем следующую реплику клиента
    gather = Gather(
        input="speech",
        action="/process-speech",
        language="ru-RU",
        speech_timeout="auto",
    )
    gather.say(ai_response, language="ru-RU")
    response.append(gather)

    return Response(str(response), mimetype="text/xml")


def llm_function(user_text: str) -> str:
    # Здесь вызываем LLM
    # Например: return llm.generate(user_text)
    pass