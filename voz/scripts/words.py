from transformers import pipeline
import sys, json
p = pipeline("automatic-speech-recognition", model="openai/whisper-large-v3-turbo", device="cpu")
r = p(sys.argv[1], return_timestamps="word", generate_kwargs={"language":"es"})
print(json.dumps([(c["text"].strip(), c["timestamp"]) for c in r["chunks"]], ensure_ascii=False))
