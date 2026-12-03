from django import template

from ..views import _conectado, _visual

register = template.Library()


@register.simple_tag(takes_context=True)
def jogador_conectado(context):
    """Quem está conectado neste celular (para a aba Perfil do menu mostrar a foto e abrir direto), ou None."""
    request = context.get("request")
    pessoa = _conectado(request) if request else None
    return _visual(pessoa) if pessoa else None