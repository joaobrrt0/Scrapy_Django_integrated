import json
import re
import os
import unicodedata
from django.core.serializers.json import DjangoJSONEncoder
from django.http import HttpResponse
from django.shortcuts import render
from produtos.models import Produto
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = os.path.join(BASE_DIR, 'mydata.json')

PALAVRAS_ARROZ  = ['rice', 'arroz']
PALAVRAS_FEIJAO = ['bean', 'feijao']

def normalizar(texto):
    return unicodedata.normalize('NFKD', texto).encode('ascii', 'ignore').decode('ascii').lower()

def extrair_peso_kg(name):
    minusculo = name.lower()
    padroes = [
        (r'(\d+(?:\.\d+)?)\s*kg', 'kg'),
        (r'(\d+(?:\.\d+)?)\s*g\b', 'g'),
        (r'(\d+(?:\.\d+)?)\s*lb', 'lb'),
    ]
    for padrao, unidade in padroes:
        matches = re.findall(padrao, minusculo)
        if matches:
            value = float(matches[-1])
            if unidade == 'kg':  return value
            elif unidade == 'g': return value / 1000
            elif unidade == 'lb': return value * 0.453592
    return None

def extrair_preco(preco_str):
    match = re.search(r'[\d.]+', preco_str)
    return float(match.group()) if match else None

def pegue_todos_produtos(request):
    produtos = list(Produto.objects.values('name', 'price', 'brand', 'description'))
    data = {'success': True, 'count': len(produtos), 'produtos': produtos}
    json_data = json.dumps(data, indent=1, cls=DjangoJSONEncoder)
    response = HttpResponse(json_data, content_type='application/json')
    response['Access-Control-Allow-Origin'] = '*'
    return response

def index(request):
    with open(JSON_PATH, encoding='utf-8') as f:
        raw = json.load(f)

    itens_arroz, itens_feijao, itens_outros = [], [], []

    for p in raw:
        name = p.get('name', '').replace('\n', ' ').strip()
        price = extrair_preco(p.get('price') or '')
        weight_kg = extrair_peso_kg(name)

        if not price or not weight_kg:
            continue

        item = {
            'name': name,
            'brand': p.get('brand', ''),
            'price': price,
            'weight_kg': round(weight_kg, 3),
            'price_per_kg': round(price / weight_kg, 2),
            'description': p.get('description', ''),
        }

        name_norm = normalizar(name)
        if any(k in name_norm for k in PALAVRAS_ARROZ):
            itens_arroz.append(item)
        elif any(k in name_norm for k in PALAVRAS_FEIJAO):
            itens_feijao.append(item)
        else:
            itens_outros.append(item)

    media_arroz  = round(sum(i['price_per_kg'] for i in itens_arroz)  / len(itens_arroz),  2) if itens_arroz  else None
    media_feijao = round(sum(i['price_per_kg'] for i in itens_feijao) / len(itens_feijao), 2) if itens_feijao else None

    return render(request, 'produtos/index.html', {
        'rice_items':  itens_arroz,
        'beans_items': itens_feijao,
        'other_items': itens_outros,
        'avg_rice':    media_arroz,
        'avg_beans':   media_feijao,
        'rice_count':  len(itens_arroz),
        'beans_count': len(itens_feijao),
        'other_count': len(itens_outros),
    })