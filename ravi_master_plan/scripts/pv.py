import sys; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
for a in sys.argv[1:]:
    im=Image.open('final/png/RNP_A0_Comprehensive_Master_Plan.png' if a=='A0' else f'final/png/RNP_Sheet_{a}.png').convert('RGB'); im.thumbnail((2000,2000)); im.save(f'pv/{a}.jpg',quality=85)
