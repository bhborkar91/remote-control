from helpers.context import Context
from fields import ReadOnlyField, StringField, Button, FieldGroup

class MessageApp:
    def get(self, context: Context):
        history = context.get_session("chat_history", "")
        return FieldGroup("Chat", [
            ReadOnlyField("history", history),
            StringField("message"),
            Button("Send", "message", "post")
        ])
    
    def post(self, context: Context):
        message = context.get_data("message", "")
        history = context.get_session("chat_history", "")
        if history:
            history += "\n"
        history += f"User: {message}\nBot: This is a response to '{message}'"
        context.set_session("chat_history", history)
        return FieldGroup("Chat", [
            ReadOnlyField("history", history),
            StringField("message", ""),
            Button("Send", "message", "post")
        ])
