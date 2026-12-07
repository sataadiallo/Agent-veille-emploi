import anthropic

client = anthropic.Anthropic(default_headers={"Accept-Encoding": "gzip, deflate"})

reponse = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=1000,
    messages=[
        {"role": "user", "content": "Dis bonjour en une phrase à Aïssatou, qui code son premier agent IA."}
    ],
)

for bloc in reponse.content:
    if bloc.type == "text":
        print(bloc.text)