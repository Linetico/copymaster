import os
from dotenv import load_dotenv
load_dotenv()
USE_MOCK = os.getenv('USE_MOCK_AI', 'true').lower() == 'true'
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
def build_prompt(payload):
    p = payload.dict() if hasattr(payload, 'dict') else payload
    prompt = (f"Crie uma {p.get('type')} para o público: {p.get('target_audience')}. " 
              f"Tom: {p.get('tone')}. Comprimento: {p.get('length')}. " 
              f"Características do produto: {p.get('product_features')}. Exemplo: {p.get('example_text')}\n\n"
              "Responda somente com o texto final.")
    return prompt
def generate_copy(prompt_text: str) -> str:
    if USE_MOCK:
        return f"[MOCK GENERATED]\n\n{prompt_text}\n\nTexto de exemplo gerado pelo modo MOCK. Ajuste USE_MOCK=false para usar a API real."
    import httpx
    headers = {'Authorization': f'Bearer {OPENAI_API_KEY}'}
    data = {'model': 'gpt-4o-mini', 'messages': [{'role': 'user', 'content': prompt_text}], 'max_tokens': 300}
    resp = httpx.post('https://api.openai.com/v1/chat/completions', json=data, headers=headers, timeout=30.0)
    resp.raise_for_status()
    rj = resp.json()
    return rj['choices'][0]['message']['content'].strip()
