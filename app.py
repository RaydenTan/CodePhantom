
from flask import Flask, render_template, request

from engine.encode import encode
from engine.decode import decode

app = Flask(__name__)

GOOGLE_FORM_URL = (
    "https://docs.google.com/forms/d/e/"
    "1FAIpQLSfh0nX4lbgszl9aVP8KP5bFTWENFvcWhzC3ikA0rpgCnPX-cA/viewform"
)


def get_int_setting(name, default):
    """Read an integer setting from the submitted form."""
    value = request.form.get(name, str(default)).strip()

    try:
        return int(value)
    except (ValueError, TypeError) as exc:
        raise ValueError(f"{name.replace('_', ' ').title()} must be a whole number.") from exc


@app.route("/", methods=["GET", "POST"])
def home():
    result = ""
    error = ""
    message = ""
    mode = "morse"
    page = request.args.get("page", "home")
    action = "decode"

    # Settings used by ciphers that require additional inputs.
    key = ""
    shift = 3
    rails = 3
    a = 5
    b = 8
    direction = "right"
    columns = 3

    if request.method == "POST":
        message = request.form.get("message", "")
        mode = request.form.get("mode", "morse").strip().lower()
        action = request.form.get("action", "decode").strip().lower()
        page = request.form.get("page", action)

        key = request.form.get("key", "").strip()
        direction = request.form.get("direction", "right").strip().lower()

        try:
            shift = get_int_setting("shift", 3)
            rails = get_int_setting("rails", 3)
            a = get_int_setting("a", 5)
            b = get_int_setting("b", 8)
            columns = get_int_setting("columns", 3)

            options = {
                "key": key or None,
                "shift": shift,
                "rails": rails,
                "a": a,
                "b": b,
                "direction": direction,
                "columns": columns,
            }

            if action == "encode":
                result = encode(message, mode, **options)
                page = "encode"

            elif action == "decode":
                result = decode(message, mode, **options)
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
        key=key,
        shift=shift,
        rails=rails,
        a=a,
        b=b,
        direction=direction,
        columns=columns,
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
