src=open('sahne.py').read()
exec(src.replace('bpy.ops.render.render(write_still=True)',''))
