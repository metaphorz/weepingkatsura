# weepingkatsura

A detailed procedural Blender model of one particular tree: a weeping katsura, *Cercidiphyllum japonicum* (Weeping Group), rebuilt from two winter photographs and shown through four seasons.

![Four seasons](renders/four_seasons_all_rendered.jpg)

All four are the model, rendered from the viewpoint recovered from the reference photograph. [`four_seasons.jpg`](renders/four_seasons.jpg) puts that photograph in the winter corner for comparison.

**[Read the illustrated guide (PDF)](docs/weepingkatsura.pdf)** · [LaTeX source](docs/weepingkatsura.tex)

## Open it

`model/weeping_katsura.blend` needs **Blender 5.3 or later**. It opens in winter.

- **Change season:** open the *Scripting* tab, choose the text `season.py`, set `SEASON` (0 winter, 1 spring, 2 summer, 3 autumn) and run it. It switches foliage, fallen leaves, sky and sun together.
- **Twigs and Branches** are curves with a geometry-nodes modifier. Thickness, bud spacing, bud size, leaf size and leaf amount are sliders there.
- **Buds and leaves are hidden in the viewport** to keep it responsive. Tick *Buds in viewport* to see them. They always render.
- For export or sculpting, tick *Render as mesh* on those modifiers. Expect several million faces.
- Six cameras are included: the photo's viewpoint, the label, the trunk and wound, the far side, under the canopy, and a bud close-up.

## Render it

**Colab:** [open `colab/render.ipynb`](https://colab.research.google.com/github/metaphorz/weepingkatsura/blob/main/colab/render.ipynb), choose an L4, T4 or A100 GPU under *Runtime > Change runtime type*, and run all cells. The first cell stops with a message if there is no graphics card.

**Mac with Apple silicon, or any computer:**

```bash
git clone https://github.com/metaphorz/weepingkatsura && cd weepingkatsura
uv venv --python 3.13 .venv && source .venv/bin/activate      # bpy 5.3 needs Python 3.13
uv pip install bpy==5.3.1 numpy scipy pillow
python scripts/render.py --shots 1 --seasons winter,spring,summer,autumn --scale 1 --spp 256 --thr .015
python scripts/sheet.py                                       # the 2 x 2 sheet; add --rendered for an all-model version
python scripts/render.py --norender --blend model/weeping_katsura.blend      # rebuild the .blend
```

`render.py` uses a graphics card if it finds one (NVIDIA, or Apple silicon through Metal) and says which.

## What comes from the photographs, and what does not

**Traced or measured from the photos**

- The trunk and 64 limbs, drawn point by point over the picture and projected into 3D through a camera matched to it.
- The pruning wound, the hooked stub, the plant label and its text, the outline of the mulch bed, the paths.
- Bud colour, node spacing and twig thickness, from the close-up of the label.

**Estimated**

- **Scale.** The lens data was missing from the file, so size rests on an assumed camera height of 1.6 m, and slightly on an assumed 24 mm equivalent phone lens. That makes the tree about 9 m tall and 11 m across. If you can measure the trunk or the label, everything can be rescaled.
- **Depth.** One viewpoint cannot give front-to-back position, so the depth of each limb was judged by overlap and by where branches touch the ground.

**Invented**

- The far side of the tree, which no photo shows, and every individual twig.
- The background trees, the last digits of the label's accession number (hidden by a twig, so left off), and the three leafy seasons, which follow published descriptions of the species rather than photos of this tree.

## Botany used

| Detail | Source |
|---|---|
| Buds opposite, small, reddish, pressed to the twig, two scales whose edges meet, no terminal bud | [Go Botany](https://gobotany.nativeplanttrust.org/species/Cercidiphyllum/japonicum/), [Virginia Tech](https://dendro.cnre.vt.edu/dendrology/syllabus/factsheet.cfm?ID=276), [Utah State](https://extension.usu.edu/treebrowser/catalog/katsuratree.php) |
| Twigs swollen at each node, pale lenticels, spur shoots on older wood | Virginia Tech, Utah State |
| Bark splitting into thin curling strips; shallow surface roots | Virginia Tech, [UF/IFAS](https://ask.ifas.ufl.edu/publication/ST143/pdf) |
| Leaves reddish-purple in spring, blue-green in summer, yellow to apricot in autumn | [Morton Arboretum](https://mortonarb.org/plant-and-protect/trees-and-plants/katsura-tree/), [University of Delaware](https://canr.udel.edu/udbg/?p=981) |
| "Weeping Group" covers all the pendulous clones | [Oregon State](https://landscapeplants.oregonstate.edu/plants/cercidiphyllum-japonicum-f-pendulum) |

## Files

| Path | What it holds |
|---|---|
| `katsura/limbs.py` | The traced limbs, in photo pixels with depth and thickness. Edit these to correct a branch |
| `katsura/cam.py` | The matched camera |
| `katsura/grow.py` | Turns the trace into 3D and grows branches and weeping twigs |
| `katsura/wood.py` | Fuses trunk, limbs and roots into one bark mesh with fissures and wound |
| `katsura/parts.py` | Buds, spur shoots, leaves, oak litter, mulch chips, turf |
| `katsura/nodes.py`, `mats.py` | Geometry-node groups and shaders |
| `katsura/scene.py`, `shots.py` | Assembly, seasons, light, cameras |
| `scripts/` | `render.py` and `sheet.py` |
| `reference/` | The two photographs of this tree. `reference/trunk/` holds bark photographs of other katsuras from Wikimedia Commons, with credits |
| `docs/` | The guide: LaTeX source, PDF, figures, and `make_figures.py` |

The label uses Liberation Serif (SIL Open Font License).
