from django.shortcuts import render, get_object_or_404
from .models import Genero, Pelicula


def cartelera(request):
    """Listado de películas obtenido mediante Django ORM."""
    peliculas = Pelicula.objects.select_related('genero').all()
    genero_id = request.GET.get('genero')
    if genero_id and genero_id.isdigit():
        peliculas = peliculas.filter(genero_id=genero_id)
    contexto = {
        'peliculas': peliculas,
        'generos': Genero.objects.all(),
        'genero_activo': int(genero_id) if genero_id and genero_id.isdigit() else None,
        'destacada': peliculas.first(),
    }
    return render(request, 'cine/cartelera.html', contexto)


def detalle_pelicula(request, pelicula_id):
    """Detalle de una película puntual, obtenido mediante Django ORM."""
    pelicula = get_object_or_404(Pelicula, pk=pelicula_id)
    contexto = {
        'pelicula': pelicula
    }
    return render(request, 'cine/detalle_pelicula.html', contexto)

def buscar(request):
    termino = request.GET.get('q', '')
    resultados = Pelicula.objects.filter(titulo__icontains=termino) if termino else Pelicula.objects.none()
    contexto = {
        'peliculas': resultados,
        'termino': termino,
        'generos': Genero.objects.all(),
        'genero_activo': None,
        'destacada': resultados.first(),
    }
    return render(request, 'cine/cartelera.html', contexto)
