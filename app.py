
from flask import Flask, render_template, request
from engine.encode import encode
from engine.decode import decode

app = Flask(__name__)

GOOGLE_FORM_URL = (
    "https://docs.google.com/forms/d/e/"
    "1FAIpQLSfh0nX4lbgszl9aVP8KP5bFTWENFvcWhzC3ikA0rpgCnPX-cA/viewform"
)


@app.route("/", methods=["GET", "POST"])
def home():
    result = ""
    error = ""
    message = ""
    mode = "morse"
    page = request.args.get("page", "home")
    action = "decode"

    if request.method == "POST":
        message = request.form.get("message", "")
        mode = request.form.get("mode", "morse").lower()
        action = request.form.get("action", "decode").lower()
        page = request.form.get("page", "decode")

        try:
            if action == "encode":
                result = encode(message, mode)
                page = "encode"

            elif action == "decode":
                result = decode(message, mode)
                page = "decode"

            else:
                error = "Unknown action."

        except (ValueError, KeyError) as exc:
            error = str(exc)

        except Exception:
            app.logger.exception("Unexpected encoding/decoding error.")
            error = (
                "Something went wrong while processing your message. "
                "Please check your input and try again."
            )

    if page not in ("home", "encode", "decode"):
        page = "home"

    return render_template(
        "index.html",
        result=result,
        error=error,
        message=message,
        mode=mode,
        action=action,
        page=page,
    )


@app.route("/settings")
def settings():
    return render_template("settings.html")


@app.route("/help")
def help_page():
    return render_template("help.html")


@app.route("/feedback")
def feedback():
    return render_template(
        "feedback.html",
        google_form_url=GOOGLE_FORM_URL,
    )


if __name__ == "__main__":
    app.run(debug=True)
