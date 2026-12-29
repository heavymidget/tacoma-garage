"""Materials: base color (sRGB hex), metalness, roughness, alpha"""
MATS = {
    'paint': ('#eceded', 0, .28), 'paint_in': ('#dfe0e0', 0, .5), 'black_trim': ('#1b1c1d', 0, .72), 'black_gloss': ('#0c0d0e', 0, .22), 'overfender': ('#1f2021', 0, .78), 'gray_trim': ('#54575a', .2, .5),
    'glass': ('#8fa09c', 0, .06, .26), 'glass_dark': ('#2a302f', 0, .08, .46), 'lens': ('#e8eef0', 0, .06, .17), 'lens_red': ('#8e0f12', 0, .16, .86), 'lens_amber': ('#c8650e', 0, .16, .9), 'reflector': ('#d5d8da', .9, .18), 'led': ('#fbfbf6', 0, .3), 'mirror': ('#c3ccd0', 1, .06),
    'rubber': ('#17181a', 0, .84), 'tire': ('#1a1b1c', 0, .9), 'boot': ('#1e1f21', 0, .7), 'hose': ('#1b1c1e', 0, .62), 'belt': ('#141516', 0, .7), 'foam': ('#2b2c2e', 0, .95),
    'black_plastic': ('#212224', 0, .6), 'plastic2': ('#2f3133', 0, .56), 'gray_plastic': ('#707478', 0, .55), 'reservoir': ('#e6e3d6', 0, .4, .62), 'white_plastic': ('#dcdcd6', 0, .45), 'connector': ('#3a3d40', 0, .5), 'filter_paper': ('#e6dfc8', 0, .95), 'blue_plastic': ('#2f64a8', 0, .5),
    'cast_alu': ('#a3a6a8', .55, .55), 'cast_alu2': ('#8f9295', .5, .6), 'alu': ('#c1c4c6', .85, .36), 'cast_iron': ('#4a4643', .35, .75), 'iron_dark': ('#2a2a2b', .3, .7), 'steel': ('#9da0a3', .85, .4), 'steel_dark': ('#5d6063', .7, .48), 'zinc': ('#b9bcbc', .8, .36), 'zinc_yellow': ('#b99e52', .75, .4), 'spring': ('#1d1e20', .2, .5), 'rotor': ('#a7a9ab', .9, .32), 'chrome': ('#dfe2e4', 1, .1),
    'frame': ('#1c1d1f', .15, .58), 'skid': ('#26282a', .25, .52), 'exhaust': ('#8d8378', .75, .52), 'heat_shield': ('#a9a9a6', .85, .45), 'rust': ('#6f4a35', .3, .85), 'brass': ('#b8954a', .85, .35), 'copper': ('#b06a42', .85, .38), 'grease': ('#7c6a34', 0, .5),
    'wheel': ('#a4a8ab', .75, .34), 'wheel_dark': ('#36393c', .55, .42),
    'yellow': ('#e0b21c', 0, .5), 'red': ('#b3221d', 0, .5), 'blue': ('#1d4f9c', 0, .5), 'green': ('#2f7a45', 0, .5), 'orange': ('#d9691e', 0, .5), 'label_w': ('#e9e9e4', 0, .6), 'label_k': ('#141414', 0, .6), 'label_y': ('#e8c52b', 0, .55),
    'fabric': ('#3a3b3d', 0, .96), 'fabric2': ('#2b2c2e', 0, .96), 'dash': ('#2a2b2d', 0, .8), 'dash2': ('#4c4e51', 0, .7), 'carpet': ('#262728', 0, 1), 'headliner': ('#a9a59b', 0, .97), 'screen': ('#07090b', 0, .12), 'silver_trim': ('#9a9da0', .6, .4),
    'fluid_red': ('#7d1a16', 0, .15, .8), 'fluid_pink': ('#d8587e', 0, .15, .75), 'fluid_oil': ('#8a5a14', 0, .15, .8), 'dark': ('#0b0b0c', 0, .95), 'bedliner': ('#2c2d2f', 0, .92), 'radiator': ('#6d7174', .6, .55), 'jack_red': ('#a8231c', .1, .42), 'stand_gray': ('#5c6063', .3, .5), 'wood': ('#a7814f', 0, .8), 'pan': ('#22252a', 0, .6),
    # inside the engine and the transmission
    'forged': ('#63666a', .65, .5), 'guide': ('#6f4a2c', 0, .5), 'friction': ('#6b5236', 0, .9), 'bronze': ('#a07a3e', .8, .4), 'gear': ('#aeb0b0', .85, .36), 'gear2': ('#8d9194', .85, .4), 'drum': ('#85888c', .75, .42),
    'copper_wire': ('#b3703f', .8, .4), 'gasket': ('#7e8286', .6, .5),
}


def lin(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]


def rgba(m): q = MATS[m]; return lin(q[0]) + [q[3] if len(q) > 3 else 1.]
