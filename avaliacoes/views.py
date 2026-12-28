from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from .forms import AvaliacaoForm, CadastroUsuarioForm, CriterioAvaliacaoForm
from .models import Avaliacao, Colaborador, CriterioAvaliacao, NotaCriterio


def _usuario_pode_avaliar(user):
    if user.is_superuser:
        return True
    colaborador = Colaborador.objects.filter(user=user).first()
    return bool(colaborador and colaborador.is_gestor)


def cadastro(request):
    if request.method == 'POST':
        form = CadastroUsuarioForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Cadastro concluído com sucesso!')
            return redirect('dashboard')
    else:
        form = CadastroUsuarioForm()
    return render(request, 'avaliacoes/cadastro.html', {'form': form})


@login_required
def dashboard(request):
    pode_avaliar = _usuario_pode_avaliar(request.user)
    qs = Avaliacao.objects.select_related('avaliado__user', 'ciclo', 'avaliador').prefetch_related(
        'notas__criterio'
    )
    if pode_avaliar:
        avaliacoes = qs.all()
    else:
        avaliacoes = qs.filter(avaliado__user=request.user)
    return render(
        request,
        'avaliacoes/dashboard.html',
        {
            'avaliacoes': avaliacoes,
            'pode_avaliar': pode_avaliar,
        },
    )


@login_required
def criterios(request):
    pode_avaliar = _usuario_pode_avaliar(request.user)
    if not pode_avaliar:
        messages.error(request, 'Apenas gestores podem gerenciar critérios de avaliação.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = CriterioAvaliacaoForm(request.POST)
        if form.is_valid():
            nome = form.cleaned_data['nome'].strip()
            existente = CriterioAvaliacao.objects.filter(nome__iexact=nome).first()
            if existente:
                existente.ativo = True
                existente.descricao = form.cleaned_data['descricao']
                existente.save()
                messages.success(request, 'Critério reativado com sucesso!')
            else:
                form.save()
                messages.success(request, 'Critério criado com sucesso!')
            return redirect('criterios')
    else:
        form = CriterioAvaliacaoForm()

    lista_criterios = CriterioAvaliacao.objects.filter(ativo=True)
    return render(
        request,
        'avaliacoes/criterios.html',
        {
            'form': form,
            'criterios': lista_criterios,
            'pode_avaliar': pode_avaliar,
        },
    )


@login_required
def excluir_criterio(request, criterio_id):
    if not _usuario_pode_avaliar(request.user):
        messages.error(request, 'Apenas gestores podem excluir critérios de avaliação.')
        return redirect('dashboard')

    if request.method == 'POST':
        criterio = get_object_or_404(CriterioAvaliacao, id=criterio_id)
        criterio.ativo = False
        criterio.save()
        messages.success(request, f'Critério "{criterio.nome}" removido.')
    return redirect('criterios')


@login_required
def nova_avaliacao(request):
    pode_avaliar = _usuario_pode_avaliar(request.user)
    if not pode_avaliar:
        messages.error(request, 'Apenas gestores podem registrar avaliações de desempenho.')
        return redirect('dashboard')

    criterios_ativos = list(CriterioAvaliacao.objects.filter(ativo=True))

    if request.method == 'POST':
        form = AvaliacaoForm(request.POST)
        notas_para_salvar = []
        erro_notas = False

        if not criterios_ativos:
            messages.error(request, 'Cadastre pelo menos um critério antes de registrar uma avaliação.')
            erro_notas = True

        for criterio in criterios_ativos:
            valor_bruto = request.POST.get(f'nota_{criterio.id}', '').strip().replace(',', '.')
            try:
                nota = Decimal(valor_bruto)
                if nota < Decimal('0') or nota > Decimal('10'):
                    messages.error(request, f'A nota de "{criterio.nome}" deve ficar entre 0 e 10.')
                    erro_notas = True
                else:
                    notas_para_salvar.append((criterio, nota))
            except (InvalidOperation, ValueError):
                messages.error(request, f'Informe uma nota válida para "{criterio.nome}".')
                erro_notas = True

        if form.is_valid() and not erro_notas:
            avaliacao = form.save(commit=False)
            avaliacao.avaliador = request.user
            avaliacao.ciclo = None
            avaliacao.save()

            for criterio, nota in notas_para_salvar:
                NotaCriterio.objects.create(
                    avaliacao=avaliacao,
                    criterio=criterio,
                    nota=nota,
                )

            messages.success(request, 'Avaliação registrada com sucesso!')
            return redirect('dashboard')
    else:
        form = AvaliacaoForm()

    return render(
        request,
        'avaliacoes/nova_avaliacao.html',
        {
            'form': form,
            'criterios': criterios_ativos,
            'pode_avaliar': pode_avaliar,
        },
    )


@login_required
def editar_avaliacao(request, avaliacao_id):
    pode_avaliar = _usuario_pode_avaliar(request.user)
    if not pode_avaliar:
        messages.error(request, 'Apenas gestores podem editar avaliações de desempenho.')
        return redirect('dashboard')

    avaliacao = get_object_or_404(Avaliacao, id=avaliacao_id)
    notas_existentes = {nc.criterio_id: nc.nota for nc in avaliacao.notas.select_related('criterio')}

    criterios_ativos = list(CriterioAvaliacao.objects.filter(ativo=True))
    ids_criterios = {c.id for c in criterios_ativos} | set(notas_existentes.keys())
    criterios_form = list(CriterioAvaliacao.objects.filter(id__in=ids_criterios).order_by('nome'))

    if request.method == 'POST':
        form = AvaliacaoForm(request.POST, instance=avaliacao)
        notas_para_salvar = []
        erro_notas = False

        for criterio in criterios_form:
            valor_bruto = request.POST.get(f'nota_{criterio.id}', '').strip().replace(',', '.')
            try:
                nota = Decimal(valor_bruto)
                if nota < Decimal('0') or nota > Decimal('10'):
                    messages.error(request, f'A nota de "{criterio.nome}" deve ficar entre 0 e 10.')
                    erro_notas = True
                else:
                    notas_para_salvar.append((criterio, nota))
            except (InvalidOperation, ValueError):
                messages.error(request, f'Informe uma nota válida para "{criterio.nome}".')
                erro_notas = True

        if form.is_valid() and not erro_notas:
            form.save()
            avaliacao.notas.all().delete()
            for criterio, nota in notas_para_salvar:
                NotaCriterio.objects.create(
                    avaliacao=avaliacao,
                    criterio=criterio,
                    nota=nota,
                )
            messages.success(request, 'Avaliação atualizada com sucesso!')
            return redirect('dashboard')
    else:
        form = AvaliacaoForm(instance=avaliacao)

    itens_criterios = [
        {
            'criterio': criterio,
            'nota': notas_existentes.get(criterio.id, ''),
        }
        for criterio in criterios_form
    ]

    return render(
        request,
        'avaliacoes/editar_avaliacao.html',
        {
            'form': form,
            'avaliacao': avaliacao,
            'itens_criterios': itens_criterios,
            'pode_avaliar': pode_avaliar,
        },
    )


@login_required
def excluir_avaliacao(request, avaliacao_id):
    if not _usuario_pode_avaliar(request.user):
        messages.error(request, 'Apenas gestores podem excluir avaliações de desempenho.')
        return redirect('dashboard')

    if request.method == 'POST':
        avaliacao = get_object_or_404(Avaliacao, id=avaliacao_id)
        avaliacao.delete()
        messages.success(request, 'Avaliação excluída com sucesso.')
    return redirect('dashboard')