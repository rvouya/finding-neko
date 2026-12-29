import sys
f=sys.argv[1]; t=open(f,encoding='utf-8').read()
if 'name: ACES sRGB' not in t:
    def rep(a,b):
        global t
        assert t.count(a)==1,(a,t.count(a)); t=t.replace(a,b)
    rep("    - !<View> {name: Filmic, colorspace: Filmic sRGB}\n","    - !<View> {name: Filmic, colorspace: Filmic sRGB}\n    - !<View> {name: ACES, colorspace: ACES sRGB}\n")
    rep("active_views: [Standard, Khronos PBR Neutral, AgX, Filmic,","active_views: [Standard, Khronos PBR Neutral, AgX, ACES, Filmic,")
    rep("\nlooks:\n",'''
  - !<ColorSpace>
    name: ACES sRGB
    family: ACES
    equalitygroup:
    bitdepth: 32f
    description: |
      ACES 1.x SDR video output transform (RRT + ODT), sRGB display
    isdata: false
    from_scene_reference: !<GroupTransform>
      children:
        - !<ColorSpaceTransform> {src: Linear CIE-XYZ E, dst: ACES2065-1}
        - !<BuiltinTransform> {style: "ACES-OUTPUT - ACES2065-1_to_CIE-XYZ-D65 - SDR-VIDEO_1.0"}
        - !<MatrixTransform> {matrix: [3.2404373564920070, -1.5371305409000549, -0.4985288240756933, 0, -0.9692674982687597, 1.8760136862977035, 0.0415560804587997, 0, 0.0556434463874256, -0.2040259700872272, 1.0572254813610864, 0, 0, 0, 0, 1]}
        - !<ExponentWithLinearTransform> {gamma: 2.4, offset: 0.055, direction: inverse}

looks:
''')
    open(f,'w',encoding='utf-8',newline='\n').write(t)
