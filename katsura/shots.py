"""Cameras. loc/tgt in metres; f35 = full-frame-equivalent focal length on the long side of a 3:4 portrait frame.
World: trunk base at the origin, +X right, +Y away from the reference photographer, +Z up."""
SHOTS=[
 dict(id=1,key='reference_view',loc='photo',size=(1932,2576)),
 dict(id=2,key='label_and_buds',loc=(.30,-4.75,.78),tgt=(.17,-2.68,.235),lens=95,size=(1932,2576),fstop=5.6,focus=(.16,-2.70,.21)),
 dict(id=3,key='trunk_and_wound',loc=(-.75,-1.75,1.45),tgt=(.0,0,1.75),lens=18,clear=.35,size=(1932,2576)),
 dict(id=4,key='opposite_side',loc=(7.2,8.6,1.9),tgt=(0,0,3.7),lens=20,size=(2576,1932)),
 dict(id=5,key='under_the_canopy',loc=(1.4,2.0,1.0),tgt=(-.1,-.1,2.6),lens=13,clear=.4,size=(1932,2576)),
 dict(id=6,key='bud_macro',loc='bud',size=(2576,1932)),
]
