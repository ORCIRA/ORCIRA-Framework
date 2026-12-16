"""Reuse the pinned reference-reading and masked adjudication routines without changing earlier intakes."""
from batch import *
PREVIOUS=STUDY.parent/'emergence'
sys.path.insert(sys.path.index(str(BASE)),str(PREVIOUS))
from panels7 import *
from links import archive,automatic,pair_material,ratings
from additions import original,assignment,exhibit_views,mapping8
from launch import instructions,mix
