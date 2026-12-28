from django.conf import settings
from django.db import models


class Colaborador(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='colaborador',
    )
    cargo = models.CharField(max_length=100)
    departamento = models.CharField(max_length=100)
    is_gestor = models.BooleanField(default=False)

    def __str__(self):
        nome = self.user.get_full_name() or self.user.username
        return f'{nome} ({self.cargo})'


class CicloAvaliacao(models.Model):
    titulo = models.CharField(max_length=100)
    data_inicio = models.DateField()
    data_fim = models.DateField()
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return self.titulo


class CriterioAvaliacao(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    descricao = models.CharField(max_length=255, blank=True)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nome']

    def __str__(self):
        return self.nome


class Avaliacao(models.Model):
    avaliado = models.ForeignKey(
        Colaborador,
        on_delete=models.CASCADE,
        related_name='avaliacoes_recebidas',
    )
    avaliador = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='avaliacoes_realizadas',
    )
    ciclo = models.ForeignKey(
        CicloAvaliacao,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='avaliacoes',
    )
    motivo_ciclo = models.CharField(max_length=120, blank=True)
    feedback = models.TextField(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criado_em']

    @property
    def rotulo_ciclo(self):
        if self.motivo_ciclo:
            return self.motivo_ciclo
        if self.ciclo:
            return self.ciclo.titulo
        return 'Avaliação pontual'

    @property
    def media_final(self):
        notas = list(self.notas.values_list('nota', flat=True))
        if not notas:
            return 0
        return round(sum(notas) / len(notas), 2)

    @property
    def status_desempenho(self):
        media = self.media_final
        if media >= 8:
            return 'Excelente'
        if media >= 6:
            return 'Satisfatório'
        return 'Necessita de melhoria'

    def __str__(self):
        return f'{self.avaliado} - {self.rotulo_ciclo} ({self.media_final})'


class NotaCriterio(models.Model):
    avaliacao = models.ForeignKey(
        Avaliacao,
        on_delete=models.CASCADE,
        related_name='notas',
    )
    criterio = models.ForeignKey(
        CriterioAvaliacao,
        on_delete=models.CASCADE,
        related_name='notas',
    )
    nota = models.DecimalField(max_digits=4, decimal_places=2)

    class Meta:
        unique_together = ('avaliacao', 'criterio')

    def __str__(self):
        return f'{self.criterio.nome}: {self.nota}'