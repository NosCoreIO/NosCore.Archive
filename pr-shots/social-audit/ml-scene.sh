#!/bin/bash
# Miniland scene (PR 4819): bl-scene.sh plus Tester and Buddy friends both ways.
bash /mnt/project-files/pr-shots/social-audit/bl-scene.sh
PGPASSWORD=password psql -h 127.0.0.1 -U postgres -d noscore -qc "insert into \"CharacterRelation\" values (gen_random_uuid(),1,2,0),(gen_random_uuid(),2,1,0)"
