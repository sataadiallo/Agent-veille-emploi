import anthropic

print("Version :", anthropic.__version__)
client = anthropic.Anthropic(max_retries=0, default_headers={"Accept-Encoding": "gzip, deflate"})
try:
    client.messages.create(
        model="claude-opus-5-5",
        max_tokens=50,
        messages=[{"role": "user", "content": "Bonjour"}],
    )
    print("Connexion OK")
except anthropic.APIConnectionError as e:
    print("Cause :", repr(e.__cause__))
    if e.__cause__ is not None:
        print("Cause profonde :", repr(e.__cause__.__cause__))