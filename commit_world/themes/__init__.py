"""Theme registry: id -> render(weeks, info, hemisphere="north") returning an SVG string.
Alpine and the city themes also take mode="night" (see NIGHT_THEMES)."""
from . import alpine
from .city import construction, medieval, metropolis, neon, tokyo, venice
from .island import archipelago, farm, floating_island, lowpoly, voxel

THEMES = {
    "alpine": alpine.render,
    "neon": neon.render,
    "metropolis": metropolis.render,
    "venice": venice.render,
    "medieval": medieval.render,
    "construction": construction.render,
    "tokyo": tokyo.render,
    "floating-island": floating_island.render,
    "farm": farm.render,
    "lowpoly": lowpoly.render,
    "archipelago": archipelago.render,
    "voxel": voxel.render,
}

NIGHT_THEMES = ("alpine", "neon", "metropolis", "venice", "medieval", "construction", "tokyo")  # render(..., mode="night")
