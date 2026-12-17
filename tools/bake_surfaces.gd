extends SceneTree
# Offline GPU texture packing. The material array order matches the shader table.
const NAMES=["brick_wall_001","cobblestone_floor_08","green_metal_rust","roof_slates_02",
	"wood_planks_grey","rustic_stone_wall","aerial_grass_rock","rock_face_03",
	"gravel_ground_01","snow_02","rusty_metal_04","brown_mud_leaves_01","pine_bark","plastered_wall_02"]
const SIDE=768

func source(n: String,k: String) -> Image:
	var path="res://.work/materials/%s_%s.jpg"%[n,k]
	var image=Image.load_from_file(path)
	assert(image!=null,"Missing "+path)
	image.resize(SIDE,SIDE,Image.INTERPOLATE_LANCZOS)
	image.convert(Image.FORMAT_RGB8)
	return image

func _initialize():
	if DisplayServer.get_name()=="headless":
		printerr("GPU is required. Run without --headless to bake the texture arrays.")
		quit(1)
		return
	var colors:Array[Image]=[]
	var surface:Array[Image]=[]
	for n in NAMES:
		var img=source(n,"Diffuse")
		var nor=source(n,"nor_gl")
		var arm=source(n,"arm")
		var normals=nor.get_data()
		var data=arm.get_data()
		var packed=PackedByteArray()
		packed.resize(SIDE*SIDE*4)
		for i in SIDE*SIDE:
			packed[i*4]=normals[i*3]
			packed[i*4+1]=normals[i*3+1]
			packed[i*4+2]=data[i*3]
			packed[i*4+3]=data[i*3+1]
		var surf=Image.create_from_data(SIDE,SIDE,false,Image.FORMAT_RGBA8,packed)
		img.generate_mipmaps()
		surf.generate_mipmaps()
		colors.append(img)
		surface.append(surf)
		img=img.duplicate()
		img.clear_mipmaps()
		img.resize(1,1,Image.INTERPOLATE_LANCZOS)
		print(n, " ",img.get_pixel(0,0))
	for i in 2:
		var arr=Texture2DArray.new()
		var err=arr.create_from_images(colors if i==0 else surface)
		if err!=OK:quit(2);return
		err=ResourceSaver.save(arr,"res://art/surfaces/"+("colors" if i==0 else "detail")+".res",ResourceSaver.FLAG_COMPRESS)
		if err!=OK:quit(3);return
	quit()
