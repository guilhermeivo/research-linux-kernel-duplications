lualatex slides
lualatex scene_c2
lualatex scene_c3a
lualatex scene_c3b
lualatex scene_c3c
lualatex scene_c3d
lualatex scene_c4b
lualatex scene_c4c-2
lualatex scene_c5
lualatex scene_c7

magick -density 300 slides.pdf -quality 100 slide-%02d.png
magick -density 300 scene_c2.pdf -quality 100 scene_c2-%02d.png
magick -density 300 scene_c3a.pdf -quality 100 scene_c3a-%02d.png
magick -density 300 scene_c3b.pdf -quality 100 scene_c3b-%02d.png
magick -density 300 scene_c3c.pdf -quality 100 scene_c3c-%02d.png
magick -density 300 scene_c3d.pdf -quality 100 scene_c3d-%02d.png
magick -density 300 scene_c4b.pdf -quality 100 scene_c4b-%02d.png
magick -density 300 scene_c4c-2.pdf -quality 100 scene_c4c-2-%02d.png
magick -density 300 scene_c5.pdf -quality 100 scene_c5-%02d.png
magick -density 300 scene_c7.pdf -quality 100 scene_c7-%02d.png


