# MINI GOLD V1.3 이미지 업로드 보관 설정

관리자에서 업로드한 이미지는 Render 재배포 후에도 유지되어야 합니다.

권장 설정:

1. Render `minigold-web` → `Disk` → Persistent Disk 추가
2. Mount Path: `/var/data`
3. Environment에 추가
   - KEY: `UPLOAD_DIR`
   - VALUE: `/var/data/minigold_uploads`
4. Save, rebuild, and deploy

Persistent Disk를 연결하지 않아도 이미지 업로드 기능 자체는 작동하지만, Render 재배포 시 업로드 파일이 사라질 수 있습니다.
