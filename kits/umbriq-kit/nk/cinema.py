"""Phone-readable paired compositions and timed cutouts. Times are local seconds."""
from PIL import Image, ImageDraw, ImageOps, ImageFilter
from .cutouts import ease, pin


def pair(left, right, size, t, start=0., end=.65, split=.5, stacked=None,
         focus=((.5,.5),(.5,.5)), accent="#f3bd72"):
    """Reveal a second still. Its crop stays fixed while the seam travels."""
    w, h = size
    vertical = h > w if stacked is None else stacked
    length = h if vertical else w
    n = round(length * split)
    if not 0 < n < length:
        raise ValueError("split leaves an empty panel")
    def fit(img, dims, center):
        return ImageOps.fit(img.convert("RGB"), dims, Image.Resampling.LANCZOS, centering=center)
    # A fixed plate prevents the left subject sliding under the moving boundary.
    canvas = fit(left, size, focus[0])
    dest = (w, h-n) if vertical else (w-n, h)
    layer = fit(right, dest, focus[1])
    edge = length - round((length-n)*ease(t,start,end))
    if edge < length:
        box = (0,edge-n,w,h-n) if vertical else (edge-n,0,w-n,h)
        canvas.paste(layer.crop(box), (0,edge) if vertical else (edge,0))
        if accent:
            line = (0,edge,w,edge) if vertical else (edge,0,edge,h)
            ImageDraw.Draw(canvas).line(line, accent, max(1,round(min(size)/300)))
    return canvas


def move(frame, layer, t, window, pivot, origin, target, angles=(0,0),
         scales=(1,1), arc=0., shadow=0):
    """Place an independent RGBA prop on a clean plate, then return its pose.
    A positive arc lifts the prop on the way. Attach child props with pose @ child.
    """
    if layer.mode != "RGBA":
        raise ValueError("use an RGBA cutout")
    u = ease(t, *window)
    def mix(a,b):
        return a+(b-a)*u
    x,y = (mix(a,b) for a,b in zip(origin,target))
    pose = pin(pivot,(x,y-4*arc*u*(1-u)),mix(*angles),mix(*scales))
    if shadow > 0:
        shade = Image.new("RGBA",layer.size,(0,0,0,0))
        shade.putalpha(layer.getchannel("A").filter(ImageFilter.GaussianBlur(shadow)))
        (pin((0,0),(shadow,2*shadow)) @ pose).draw(frame,shade,.38)
    pose.draw(frame,layer)
    return pose
