curl -sf http://127.0.0.1:8765/api/health
python -m brain.web --host 127.0.0.1 --port 8765
python -m pip install -r requirements-ml.txt
export BRAIN_ENABLE_BERT=1
export BRAIN_BERT_MODEL=bert-large-uncased
# Optional PEFT adapter directory:
export BRAIN_LORA_ADAPTER=/absolute/path/to/adapter
python -m brain.web
