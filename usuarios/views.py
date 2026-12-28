from django.shortcuts import render


def cadastro_produto(request):
    produto = None
    erro = None

    if request.method == 'POST':
        nome = request.POST.get('nome', '').strip()
        marca = request.POST.get('marca', '').strip()
        preco_raw = request.POST.get('preco', '').strip().replace(',', '.')
        quantidade_raw = request.POST.get('quantidade', '').strip()
        categoria = request.POST.get('categoria', '').strip()

        try:
            preco = float(preco_raw)
            quantidade = int(quantidade_raw)

            if preco < 0 or quantidade < 0:
                erro = 'Preço e quantidade em estoque não podem ser negativos.'
            else:
                valor_total = preco * quantidade
                produto = {
                    'nome': nome,
                    'marca': marca,
                    'preco': f'{preco:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.'),
                    'quantidade': quantidade,
                    'categoria': categoria,
                    'valor_total': f'{valor_total:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.'),
                }
        except ValueError:
            erro = 'Digite valores numéricos válidos para preço e quantidade em estoque.'

    return render(request, 'cadastro_produto.html', {
        'produto': produto,
        'erro': erro,
    })