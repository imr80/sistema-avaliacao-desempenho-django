from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Avaliacao, Colaborador, CriterioAvaliacao


CARGOS_CHOICES = [
    ('', 'Selecione o cargo...'),
    ('Analista de Sistemas', 'Analista de Sistemas'),
    ('Desenvolvedor', 'Desenvolvedor'),
    ('Suporte Técnico', 'Suporte Técnico'),
    ('Coordenador', 'Coordenador'),
    ('Estagiário', 'Estagiário'),
]

DEPARTAMENTOS_CHOICES = [
    ('', 'Selecione o departamento...'),
    ('Tecnologia da Informação', 'Tecnologia da Informação'),
    ('Recursos Humanos', 'Recursos Humanos'),
    ('Administrativo', 'Administrativo'),
    ('Financeiro', 'Financeiro'),
    ('Operações', 'Operações'),
]


class CadastroUsuarioForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=100,
        required=True,
        label='Nome completo',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: João da Silva'}),
    )
    email = forms.EmailField(
        required=True,
        label='E-mail corporativo',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'joao@empresa.com'}),
    )
    cargo = forms.ChoiceField(
        choices=CARGOS_CHOICES,
        required=True,
        label='Cargo',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    departamento = forms.ChoiceField(
        choices=DEPARTAMENTOS_CHOICES,
        required=True,
        label='Departamento',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    is_gestor = forms.BooleanField(
        required=False,
        label='Este usuário é gestor (pode realizar avaliações)',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'email', 'cargo', 'departamento', 'is_gestor']
        labels = {
            'username': 'Usuário de acesso (login)',
        }
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: joao.silva'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].help_text = ''
        self.fields['password1'].label = 'Senha'
        self.fields['password1'].help_text = 'Mínimo de 8 caracteres (não use apenas números).'
        self.fields['password1'].widget.attrs.update(
            {'class': 'form-control', 'placeholder': 'Digite uma senha segura'}
        )
        self.fields['password2'].label = 'Confirmar senha'
        self.fields['password2'].help_text = ''
        self.fields['password2'].widget.attrs.update(
            {'class': 'form-control', 'placeholder': 'Repita a senha'}
        )

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            Colaborador.objects.create(
                user=user,
                cargo=self.cleaned_data['cargo'],
                departamento=self.cleaned_data['departamento'],
                is_gestor=self.cleaned_data['is_gestor'],
            )
        return user


class CriterioAvaliacaoForm(forms.ModelForm):
    class Meta:
        model = CriterioAvaliacao
        fields = ['nome', 'descricao']
        labels = {
            'nome': 'Nome do critério',
            'descricao': 'Descrição (opcional)',
        }
        widgets = {
            'nome': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': 'Ex: Comunicação, Qualidade de código'}
            ),
            'descricao': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': 'O que será avaliado neste critério'}
            ),
        }


class AvaliacaoForm(forms.ModelForm):
    class Meta:
        model = Avaliacao
        fields = ['avaliado', 'motivo_ciclo', 'feedback']
        labels = {
            'avaliado': 'Colaborador avaliado',
            'motivo_ciclo': 'Nome do ciclo / Motivo da avaliação',
            'feedback': 'Feedback / Plano de melhoria',
        }
        widgets = {
            'avaliado': forms.Select(attrs={'class': 'form-select'}),
            'motivo_ciclo': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Ex: Ciclo Q1 2027, Revisão de experiência, Feedback de projeto',
                }
            ),
            'feedback': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 3,
                    'placeholder': 'Pontos fortes, gargalos e próximos passos...',
                }
            ),
        }