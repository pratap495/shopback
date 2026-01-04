import pika
import json
import os

def publish_event(event_type: str, data: dict):
    # Use the environment variable for the host, defaulting to 'localhost' for local development
    rabbitmq_host = os.getenv("RABBITMQ_HOST", "localhost")
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=rabbitmq_host)
    )
    channel = connection.channel()

    channel.exchange_declare(
        exchange="commerce.exchange",
        exchange_type="fanout"
    )

    channel.basic_publish(
        exchange="commerce.exchange",
        routing_key="",
        body=json.dumps({
            "eventType": event_type,
            "data": data
        })
    )

    connection.close()
