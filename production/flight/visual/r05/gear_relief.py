"""Mac checkpoint 05 gear surface trial, 04 parent, unchanged original r03 covers.

AW04 at 15 s and AW21 at 24.2/25 s support subdued, rounded cover relief.
Placement follows the existing Covers art and the r04 UV proof. Depth is
an artist choice; the analytic mask contains height only.
"""


def apply():
    import bpy
    import hashlib
    import struct
    from math import cos, radians, sin
    import numpy as np

    changed, held = {}, {}
    image_name = "TJ • V05 Cover relief"
    width, height = 1536, 768
    # Finer seam around the coordinator's raised round-ended trial.
    # Keep the original digits intact. Quiet the provisional straight rows.
    from cover_shape import RUNS
    channels=RUNS
    uv_proof = {
        "L": "c2f90ffbb8e7cf7f337370580d9bda70562412b6c59d92501f370921b8478a9f",
        "R": "d8fc25483d64d9d8cba67b3018740fc7e3aa903cf98b403a8e3a1ec451ad9e9e",
    }

    def bindings(material):
        return {(obj.name, index) for obj in bpy.data.objects
                for index, slot in enumerate(obj.material_slots)
                if slot.material == material}

    def linked_from(socket, node, output_name):
        return (len(socket.links) == 1
                and socket.links[0].from_node == node
                and socket.links[0].from_socket.name == output_name)

    def verify_doors(material):
        expected = {(f"SM_TJ_MainDoor_{side}", 0) for side in ("L", "R")}
        if bindings(material) != expected:
            raise ValueError("DoorDigits is not exclusive to the two inclined covers")
        for side, digest in uv_proof.items():
            obj = bpy.data.objects[f"SM_TJ_MainDoor_{side}"]
            if obj.type != 'MESH' or len(obj.data.vertices) != 690 or len(obj.data.polygons) != 688:
                raise ValueError(f"{side}: parent cover topology differs")
            uv = obj.data.uv_layers.get("UV_Covers")
            if uv is None or len(uv.data) != 2752:
                raise ValueError(f"{side}: parent Covers UV missing or changed")
            # Exact loop coordinates and face-material membership from
            # art.json. The relief footprint was checked within slot zero.
            fingerprint = hashlib.sha256()
            for loop in uv.data:
                fingerprint.update(struct.pack("<ff", *loop.uv))
            for polygon in obj.data.polygons:
                fingerprint.update(struct.pack("<I", polygon.material_index))
            if fingerprint.hexdigest() != digest:
                raise ValueError(f"{side}: UV/face assignment differs from proof")

    def relief():
        material = bpy.data.materials.get("M_TJ_DoorDigits")
        if material is None or material.node_tree is None:
            raise ValueError("DoorDigits parent tree missing")
        verify_doors(material)
        tree = material.node_tree
        nodes = tree.nodes
        uv = nodes["UV Map"]
        original = nodes["Image Texture"]
        overlay = nodes["Mix (Legacy).001"]
        shader = nodes["Principled BSDF"]
        original_bump = nodes["Bump"]
        if (uv.uv_map != "UV_Covers" or original.image is None
                or original.image.name != "TJ • Covers • LA-5097"
                or tuple(original.image.size) != (width, height)
                or not original.image.packed_file
                or not linked_from(original.inputs["Vector"], uv, "UV")
                or not linked_from(overlay.inputs["Factor"], original, "Alpha")
                or not linked_from(shader.inputs["Base Color"], overlay, "Color")
                or not linked_from(shader.inputs["Normal"], original_bump, "Normal")):
            raise ValueError("Inherited Covers artwork or normal chain differs")
        if (bpy.data.images.get(image_name) is not None
                or nodes.get("V05 Cover Relief Image") is not None
                or nodes.get("V05 Cover Relief Bump") is not None):
            raise ValueError("Cover relief trial already present")

        # paint.py Plate('Covers',1536,-1.6,1.6,.333,768,1,False).
        # Blender pixel rows increase with UV v, unlike the PIL art plate.
        x = (np.arange(width, dtype=np.float64)[None, :] + 0.5) / width * 3.2 - 1.6
        y = (np.arange(height, dtype=np.float64)[:, None] + 0.5) / height * 1.6 + 0.333
        field = np.full((height, width), 0.5, dtype=np.float32)
        footprint = np.zeros((height, width), dtype=bool)
        retention=np.full((height,width),.248,dtype=np.float32)
        protect=np.zeros_like(footprint)
        counts = {}
        for side, sign in (("L", 1), ("R", -1)):
            angle = radians(sign * 27)
            dx, dy = x - sign * 0.728, y - 0.947
            u = sign * (dx * cos(angle) + dy * sin(angle))
            v = -dx * sin(angle) + dy * cos(angle)
            counts[side] = []
            number=(np.abs(u)<.141)&(np.abs(v)<.104)
            protect |= number
            retention[number]=1.
            for start,end,radius,rise in channels:
                du, dv = end[0] - start[0], end[1] - start[1]
                t = np.clip(((u - start[0]) * du + (v - start[1]) * dv)
                            / (du * du + dv * dv), 0.0, 1.0)
                distance = np.hypot(u - start[0] - t * du, v - start[1] - t * dv)
                inside=distance<radius+.006
                footprint|=inside
                counts[side].append(int(inside.sum()))
                # Suppress repetitive, conjectural rows under the dome.
                # The narrow etched outline follows the perimeter of the mesh.
                retention[inside]=0.
                edge=distance-radius-.0022
                field-=(.175*np.exp(-(edge/.00235)**2)).astype(np.float32)
                field+=(.056*np.exp(-((edge-.00395)/.00265)**2)).astype(np.float32)
        if len(original.image.pixels)!=width*height*4:raise ValueError("Unexpected channel count")
        art=np.empty(width*height*4,dtype=np.float32)
        original.image.pixels.foreach_get(art)
        ink=art.reshape(height,width,4)[:,:,3]>.01
        padded=np.pad(ink & protect,2,mode='constant')
        if any(np.any(footprint & padded[j:j+height,i:i+width])
               for j in range(5) for i in range(5)) or np.any(retention[ink & protect]<1.0):
            raise ValueError("Profile conflicts with original digits")

        # Create a separate packed height image. No colour art is sampled
        # into the mask; the alpha read above is a placement guard only.
        pixels = np.ones((height, width, 4), dtype=np.float32)
        pixels[:,:,0]=field
        pixels[:,:,1]=retention
        pixels[:,:,2]=0.
        image = bpy.data.images.new(image_name, width=width, height=height, alpha=False)
        image.colorspace_settings.name = 'Non-Color'
        image.pixels.foreach_set(pixels.ravel())
        image.update()
        image.filepath_raw = "//paint/Cover-relief-v05.png"
        image.file_format = 'PNG'
        image.pack()
        if image.packed_file is None:
            bpy.data.images.remove(image)
            raise ValueError("Cover height image did not pack")

        tex = nodes.new('ShaderNodeTexImage')
        tex.name = "V05 Cover Relief Image"
        tex.label = "Rounded shallow cover relief"
        tex.location = (-749, 1200)
        tex.image = image
        tex.extension = 'EXTEND'
        tex.interpolation = 'Linear'
        bump = nodes.new('ShaderNodeBump')
        bump.name = "V05 Cover Relief Bump"
        bump.label = "Shallow channels over existing microtexture"
        bump.location = (350, -194)
        bump.inputs["Strength"].default_value = 0.45
        bump.inputs["Distance"].default_value = 0.004
        tree.links.new(uv.outputs["UV"], tex.inputs["Vector"])
        split=nodes.new("ShaderNodeSeparateColor")
        split.location=(-442,1119)
        split.label="Outline and printed detail"
        tree.links.new(tex.outputs["Color"],split.inputs[0])
        tree.links.new(split.outputs[0],bump.inputs["Height"])
        opacity=nodes.new("ShaderNodeMath")
        opacity.operation='MULTIPLY'
        opacity.location=(-209,937)
        opacity.label="Quiet fasteners. Keep the 97."
        tree.links.new(split.outputs[1],opacity.inputs[0])
        tree.links.new(original.outputs["Alpha"],opacity.inputs[1])
        tree.links.new(opacity.outputs[0],overlay.inputs["Factor"])
        tree.links.new(original_bump.outputs["Normal"], bump.inputs["Normal"])
        tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
        return {
            "material": material.name, "image": image.name, "packed": True,
            "size": [width, height], "uv": uv.uv_map,
            "rounded_joins_per_side": 2, "original_digit_texels": int((ink & protect).sum()), "footprint_pixels": counts,
            "strength": 0.45, "distance": 0.004,
        }

    try:
        changed["M_TJ_DoorDigits"] = relief()
    except (ValueError, KeyError, AttributeError) as exc:
        held["M_TJ_DoorDigits"] = str(exc)

    # The r03 inner-leg close view has a very sharp reflected patch.
    # Soften only the already-isolated exposed metal shader on the main
    # sleeves; the painted portion and original polished mask stay intact.
    cuff_name = "M_TJ_V01_CuffEnamel"
    cuff = bpy.data.materials.get(cuff_name)
    expected_cuff = {(f"SM_TJ_{part}_{side}", 0) for side in ("L", "R")
                     for part in ("Cuff", "MainBand0", "MainBand1", "MainBand2")}
    if cuff is not None and cuff.node_tree is not None and bindings(cuff) == expected_cuff:
        metal = cuff.node_tree.nodes.get("Principled BSDF.001")
        mix = cuff.node_tree.nodes.get("Mix Shader")
        if (metal is not None and metal.label == "Exposed metal" and mix is not None
                and linked_from(mix.inputs[2], metal, "BSDF")
                and not metal.inputs["Roughness"].is_linked
                and abs(metal.inputs["Roughness"].default_value - 0.16) < 0.0001):
            metal.inputs["Roughness"].default_value = 0.19
            changed[cuff_name] = {"exposed_metal_roughness": [0.16, 0.19]}
        else:
            held[cuff_name] = "Exposed metal shader or parent value differs"
    else:
        held[cuff_name] = "Main cuff material usage differs"

    # R03's tyre/contact response and the seven-mark colour/height/roughness
    # channels already resolve in day and shade. Keep these masks and the
    # inner/nose artwork, B recesses and new pale rim as approved.
    return {"changed": changed, "held": held}
