"""Lance un script de ce dossier avec Blender 5.3 :
   blender --background --factory-startup --python-exit-code 1 --python lancer.py -- <script.py> [arguments]"""
import sys, os, runpy
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
args = sys.argv[sys.argv.index('--') + 1:]
sys.argv = [os.path.join(ICI, args[0])] + args[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
