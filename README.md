# Cassiiopeia.github.io
Cassiiopeia 개인 사이트: 오픈소스 프로젝트 모음 (https://cassiiopeia.github.io/), app-ads.txt 호스팅

## 첫 화면 다시 빌드하기
GitHub Pages 가 이 레포 루트를 그대로 보여 줍니다 (워크플로 없음). 문구는 `site/content.ko.json` 에서 고치고, 빌드한 결과를 루트에 커밋합니다.

```sh
python3 site/build.py /tmp/hub-build
cp /tmp/hub-build/index.html /tmp/hub-build/style.css .
rm -rf img && cp -r /tmp/hub-build/img img
```

`app-ads.txt`, `google89a0d6ac0049ff75.html` 은 빌드와 상관없는 파일이니 그대로 둡니다.

`pro-linkedin/`는 이름이 바뀐 [pro-linkku](https://cassiiopeia.github.io/pro-linkku/) 소개 페이지로 넘기는 페이지입니다. `robots.txt`에는 각 소개 페이지의 사이트맵 주소가 있습니다.
