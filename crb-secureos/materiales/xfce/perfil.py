"""Configurar un perfil Xfce aprovechando la edición DE y la base común CRB."""
import sys
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET

w=Path(sys.argv[1])
r=w/"wm"
orig=w/"de/etc/skel"
skel=r/"etc/skel"
xml=skel/".config/xfce4/xfconf/xfce-perchannel-xml"
xml.mkdir(parents=True,exist_ok=True)
sample=orig/".config/xfce4/xfconf/xfce-perchannel-xml"
def xmlfile(f,tree):
    ET.indent(tree)
    ET.ElementTree(tree).write(xml/f,encoding="utf-8",xml_declaration=True)
def prop(p,n,t,v=None):
    e=p.find(f"property[@name='{n}']")
    if e is None: e=ET.SubElement(p,"property",name=n)
    e.set("type",t)
    if v is not None: e.set("value",str(v))
    return e
for theme in ("Lavanda-Dark-Compact-Tokyonight","cirkles"):
    shutil.copytree(orig/".themes"/theme,r/"usr/share/themes"/theme,dirs_exist_ok=True)
for name in ("thunar.xml","xfce4-taskmanager.xml","xfce4-appfinder.xml"):
    shutil.copy2(sample/name,xml/name)
settings=ET.parse(sample/"xsettings.xml").getroot()
prop(prop(settings,"Net","empty"),"IconThemeName","string","Adwaita")
prop(prop(settings,"Gtk","empty"),"CursorThemeName","string","Adwaita")
prop(prop(settings,"Gtk","empty"),"CursorThemeSize","int","28")
xmlfile("xsettings.xml",settings)
xfwm=ET.Element("channel",name="xfwm4",version="1.0")
g=prop(xfwm,"general","empty")
for n,t,v in [("theme","string","cirkles"),("use_compositing","bool","true"),("button_layout","string","O|HMC"),("focus_mode","string","click"),("workspace_count","int","4")]:
    prop(g,n,t,v)
xmlfile("xfwm4.xml",xfwm)
# Preserve XFCE defaults for window management (including Alt+Tab).
shortcuts=ET.parse(r/"etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-keyboard-shortcuts.xml").getroot()
for group in shortcuts.findall("property"):
    d=group.find("property[@name='default']")
    if d is None: continue
    c=group.find("property[@name='custom']")
    if c is not None: group.remove(c)
    from copy import deepcopy
    c=deepcopy(d)
    c.set("name","custom")
    group.append(c)
    prop(c,"override","bool","true")
    if group.get("name")=="commands":
        for key,cmd in {"<Super>Return":"terminal-crb","<Super>a":"crb-aplicaciones","<Super>e":"thunar","<Super>i":"xfce4-settings-manager","<Super>d":"xfce4-popup-whiskermenu"}.items(): prop(c,key,"string",cmd)
xmlfile("xfce4-keyboard-shortcuts.xml",shortcuts)
p=ET.Element("channel",name="xfce4-panel",version="1.0")
prop(p,"configver","int",2)
panels=prop(p,"panels","array");ET.SubElement(panels,"value",type="int",value="1")
prop(panels,"dark-mode","bool","true")
bar=prop(panels,"panel-1","empty")
for n,t,v in [("position","string","p=10;x=0;y=0"),("length","uint",100),("position-locked","bool","true"),("size","uint",44),("icon-size","uint",25)]:
    prop(bar,n,t,v)
ids=prop(bar,"plugin-ids","array")
plugins=prop(p,"plugins","empty")
order=["whiskermenu","launcher","launcher","launcher","tasklist","separator","pager","systray","pulseaudio","clock","actions"]
apps={2:"crb-aplicaciones",3:"thunar",4:"crb-de-ajustes"}
for num,kind in enumerate(order,1):
    ET.SubElement(ids,"value",type="int",value=str(num)); plugin=prop(plugins,"plugin-"+str(num),"string",kind)
    if num in apps:
        items=prop(plugin,"items","array");ET.SubElement(items,"value",type="string",value=apps[num]+".desktop")
    if kind=="separator":
        prop(plugin,"expand","bool","true"); prop(plugin,"style","uint",0)
    if kind=="clock": prop(plugin,"digital-format","string","%H:%M")
xmlfile("xfce4-panel.xml",p)
shutil.copy2(xml/"xfce4-panel.xml",r/"etc/xdg/xfce4/panel/default.xml")
panel=skel/".config/xfce4/panel";panel.mkdir(exist_ok=True)
(panel/"whiskermenu-1.rc").write_text("button-title=Inicio\nshow-button-title=true\nshow-button-icon=true\nbutton-icon=distributor-logo-debian\n")
css=skel/".config/gtk-3.0";css.mkdir(exist_ok=True)
(css/"gtk.css").write_text(".xfce4-panel { background-color:#101424; color:#edf5f4; }\n.xfce4-panel button:hover { background-color:#354061; }\n.xfce4-panel button:checked { background-color:#48517a; }\n#whiskermenu-button { color:#83e4c1; padding:0 9px; }\n")
local=r/"usr/local/share/applications"
def desktop(file,name,cmd,icon,cats):
    (local/(file+".desktop")).write_text(f"[Desktop Entry]\nType=Application\nName={name}\nExec={cmd}\nIcon={icon}\nCategories={cats}\nTerminal=false\n")
icons="/usr/local/share/crb-inicio/iconos/"
desktop("crb-de-ajustes","Ajustes de Xfce","xfce4-settings-manager",icons+"preferences-system.png","Settings;")
desktop("crb-inicio-ajustes","Ajustes del sistema","xfce4-settings-manager",icons+"preferences-system.png","Settings;")
desktop("crb-de-efectos","Efectos de CRB","crb-xfce ajustes",icons+"audio-volume-medium.png","Settings;X-XFCE-SettingsDialog;X-XFCE-PersonalSettings;")
desktop("crb-de-archivos","Carpeta personal","thunar",icons+"system-file-manager.png","Utility;FileManager;")
desktop("crb-de-volumen","Volumen y dispositivos","pavucontrol",icons+"audio-volume-medium.png","Settings;AudioVideo;")
for num,name in apps.items():
    path=panel/f"launcher-{num}";path.mkdir(exist_ok=True)
    src=local/(name+".desktop")
    if not src.exists(): src=r/"usr/share/applications"/(name+".desktop")
    shutil.copy2(src,path/src.name)
# The user can run the same graphical catalogue from the native panel or keyboard.
auto=r/"etc/xdg/autostart/crb-xfce.desktop"
auto.write_text("[Desktop Entry]\nType=Application\nName=Bienvenida CRB\nExec=crb-xfce\nOnlyShowIn=XFCE;\nTerminal=false\n")
override=skel/".config/autostart"
override.mkdir(exist_ok=True)
(override/"calamares-desktop-icon.desktop").write_text("[Desktop Entry]\nType=Application\nName=Instalador de la sesión live\nHidden=true\n")
installer=r/"usr/share/applications/calamares-install-debian.desktop"
installer.write_text("[Desktop Entry]\nType=Application\nName=Instalar CRB SecureOS\nComment=Instalar el sistema en disco con Calamares\nExec=crb-instalar\nIcon=install-debian\nTerminal=false\nCategories=System;\n")
(r/"etc/lightdm/lightdm.conf.d/80-crb.conf").write_text("[Seat:*]\nuser-session=xfce\nautologin-session=xfce\n")
(r/"etc/crb-secureos/variante").write_text("xfce\n")
(skel/".dmrc").write_text("[Desktop]\nSession=xfce\n")
osr=r/"usr/share/crb-secureos/os-release"
osr.write_text(osr.read_text().replace("1.3 (Debian 13)","1.3 (Xfce, Debian 13)"))
dm=r/"etc/calamares/modules/displaymanager.conf"
if '\ndefaultDesktopEnvironment:' not in dm.read_text(): dm.write_text(dm.read_text()+'\ndefaultDesktopEnvironment:\n  executable: "startxfce4"\n  desktopFile: "xfce"\n')
# XFCE default background works before any screen-specific settings are created.
desk=ET.Element("channel",name="xfce4-desktop",version="1.0")
back=prop(desk,"backdrop","empty")
prop(back,"single-workspace-mode","bool","true")
prop(back,"single-workspace-number","int",0)
for output in ("Virtual-1","VGA-1","Virtual1","default"):
    screen=prop(back,"screen0","empty");mon=prop(screen,"monitor"+output,"empty");ws=prop(mon,"workspace0","empty")
    prop(ws,"last-image","string","/usr/share/backgrounds/crb-secureos/escritorio.png");prop(ws,"image-style","int",5)
xmlfile("xfce4-desktop.xml",desk)
(skel/"LEEME.txt").write_text("""CRB SecureOS · Edición de escritorio Xfce
El botón Inicio abre el buscador. Usa el ratón para seleccionar, mover y redimensionar ventanas. Haz clic derecho en el fondo para ver las opciones del escritorio.

La barra inferior permite abrir el Centro de aplicaciones, la carpeta personal y los ajustes. A la derecha están el volumen y el reloj.
Windows + A abre el catálogo de 26 aplicaciones. Windows + E abre Thunar. Windows + Enter abre KeyFox. Windows + I abre los ajustes. Alt + Tab cambia de ventana.
En Inicio busca «Efectos de CRB» para activar o desactivar el movimiento y el saludo de voz. En las preferencias de sonido puedes probar la salida.
El instalador Calamares está en el escritorio de la sesión en vivo. Antes de instalar en disco, revisa en el resumen cuál es el disco elegido.
El entorno web local de la edición incluye Apache, PHP, MariaDB, PostgreSQL y phpMyAdmin. Ejecuta crb-verificar para comprobarlo.
""")

