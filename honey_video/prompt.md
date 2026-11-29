# 마누카 꿀 × 검은 돌, 5초 슬로모션

- 길이 5초, 24fps(= 120프레임), 9:16, 소리 없음
- 참고 이미지: ① 병 위 꿀(색과 질감) ② 꿀이 흐르는 검은 돌(돌 모양과 질감)
- 추천 모델: Seedance 2.5 (`omni_reference`, 1080p, `generate_audio=false`)

## 메인 프롬프트 (영어로 넣는 게 결과가 가장 좋다)

```
Ultra-slow-motion luxury product macro shot, 5 seconds, locked-off camera, seamless pure white
infinity background (#FFFFFF, no gradient, no horizon line, no props).

SUBJECT: two smooth, matte black basalt river stones stacked slightly offset at center frame,
fine stone grain visible, soft natural edges, exactly like reference image 2.

ACTION: from the top of frame, a single thick ribbon of raw Manuka honey descends extremely slowly
onto the upper stone. The honey is dense and creamy-viscous like reference image 1: deep amber-gold
with an opaque, buttery-orange body, almost toffee thickness, with tiny suspended micro-bubbles and
crystal specks. The stream stretches and thins under its own weight, folds and coils on contact,
building a glossy mound that then creeps lazily over the curved edge of the stone, forming one
heavy rounded drip that hangs, stretches and slowly pools onto the white floor. Movement feels
heavy, sticky and luxurious — never runny, never splashing, no droplets flying.

LIGHT: high-key softbox lighting from above and the left, crisp specular highlights rolling along
the honey surface, warm subsurface glow inside the honey where light passes through, soft
realistic contact shadow under the stones, faint reflection of the honey pool on the white floor.

CAMERA: 100mm macro lens look, eye-level, very slight slow push-in, shallow depth of field with the
honey and stone edge tack-sharp, 24fps with high-speed-camera smoothness (Phantom Flex look),
physically accurate viscous fluid simulation, 8K commercial food photography quality,
clean color grade with true whites and rich amber.
```

## 네거티브 프롬프트 (지원하는 모델만)

```
runny liquid, water, splashing, fast motion, jitter, flicker, morphing stones, extra stones,
grey or dark background, gradient background, text, logo, label, jar, spoon, hands,
oversaturated orange, plastic look, CGI look, motion blur smear, cut, scene change
```

## 참고 영상(Gemini)과 다른 점
배경을 어두운 갈색에서 완전한 흰색으로 바꿨다. 꿀은 흐르는 소스가 아니라 꾸덕한 마누카 질감으로 했다. 속도는 영상 전체에 걸쳐 일정하게 아주 느리다.
