#!/bin/sh
# Builds one or both new Ashen from the fitted body to the FBX. sh Tools/AshenNeu/Bau.sh "Gelb Violett" [form]
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; T=Tools/AshenNeu
bau(){ export HELD=$1; A=Art/Helden/$1
 r(){ "$B" -b --factory-startup "$1" -P $T/$2.py -- $3 2>&1 | grep -E "INFO|Traceback|Error:|File \"|MODEL" | grep -v "EnvSampler" | cut -c1-260 | sed "s/^/$HELD $2 /"; }
 r $A/Basis.blend Model; r $A/Zwischen.blend Cloth
 [ "$2" = form ] || { r $A/Modell.blend Paint 2048; r $A/Fertig.blend Export; }; }
for h in $1; do bau $h $2 & done; wait
