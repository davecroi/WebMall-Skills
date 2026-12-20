# OpenRouter Budget History

Remaining balance of this project's API key (limit minus usage), logged after every command that calls OpenRouter; cost is the drop from the previous balance.

| Timestamp | Balance ($) | Cost since previous ($) | Note |
|---|---|---|---|
| 2026-10-24 20:46:52 CEST | 89.4152 | n/a (first entry) | Initial baseline (key balance) |
| 2026-10-25 14:33:42 CET | 89.2750 | 0.1402 | GLM benchmark, 5 tasks (z-ai/glm-5.3-flash, study 2026-10-24_20-55-44 deepseek-fix-check) |
| 2026-10-26 09:57:41 CET | 88.1109 | 1.1641 | run_webmall_study skills-test, 33 tasks (z-ai/glm-5.3-flash, study 2026-10-25_14-34-33) |
| 2026-10-27 10:25:18 CET | 86.7809 | 1.3300 | run_webmall_study skills-test, 33 tasks, base skill (z-ai/glm-5.3-flash, study 2026-10-26_12-42-20) |
| 2026-10-27 10:34:04 CET | 86.7809 | -0.0000 | OpenRouter endpoints price lookup for z-ai/glm-5.3-flash (no inference) |
| 2026-11-01 09:42:44 CET | 84.0982 | 2.6827 | SkillOpt glm_blank (z-ai/glm-5.3-flash, blank init, 2 epochs, logged late on 2026-11-01) |
| 2026-11-04 03:35:00 CET | 77.8852 | 6.2130 | SkillOpt glm_blank resume, steps 5-8 (z-ai/glm-5.3-flash) |
| 2026-11-04 11:52:13 CET | 77.8826 | 0.0026 | OpenRouter activity + endpoints lookup for z-ai/glm-5.3-flash (no inference) |
| 2026-11-05 12:37:12 CET | 77.8184 | 0.0642 | Parallel trial n_jobs=5 (Ray), webmall_deepseek_fix_check_v1.0, 5 tasks, no skill (z-ai/glm-5.3-flash, study 2026-11-05_12-20-31 ..._parallel5) |
| 2026-11-05 14:47:42 CET | 77.8184 | -0.0000 | OpenRouter /api/v1/models price lookup for optimizer comparison (no inference) |
| 2026-11-05 15:32:13 CET | 77.8184 | -0.0000 | Logged late: AgentLab live /models pricing test (15:24) + stealth/crouton-alpha xhigh test request, 403 region block (15:30) |
| 2026-11-05 15:35:48 CET | 77.8184 | -0.0000 | google/gemma-4-26b-a4b-it:free test request (1 short prompt) |
| 2026-11-05 15:38:28 CET | 77.8184 | -0.0000 | google/gemma-4-26b-a4b-it:free test request via google-ai-studio, reasoning enabled (1 short prompt) |
| 2026-11-05 15:39:09 CET | 77.8184 | -0.0000 | OpenRouter /key + /credits lookup for free-model rate limits (no inference) |
| 2026-11-05 15:52:32 CET | 77.8184 | -0.0000 | gemma-4-26b-a4b-it:free parallel trial n_jobs=5, webmall_deepseek_fix_check_v1.0, 5 tasks, no skill, AgentLab revert-reasoning-retry (all 5 aborted on 429 RetryError; study 2026-11-05_15-42-21 ..._parallel5) |
| 2026-11-05 15:59:40 CET | 77.8184 | -0.0000 | OpenRouter endpoints lookup for google/gemma-4-26b-a4b-it (no inference) |
| 2026-11-05 16:00:11 CET | 77.8184 | -0.0000 | google/gemma-4-26b-a4b-it (paid, sort price) test request (1 short prompt) |
| 2026-11-05 20:26:10 CET | 77.1913 | 0.6271 | run_webmall_study skills-test, 33 tasks, no skill, n_jobs=5 Ray (z-ai/glm-5.3-flash, study 2026-11-05_19-04-34) |
| 2026-11-05 21:05:47 CET | 77.0069 | 0.1844 | rerun 8 harness-failed tasks of skills-test, no skill, n_jobs=5, after None-content + evaluator settle fixes (z-ai/glm-5.3-flash, study 2026-11-05_20-37-23 ...rerun8..._parallel5) |
| 2026-11-05 23:46:04 CET | 76.5338 | 0.4731 | run_webmall_study skills-test, 33 tasks, skill lite, n_jobs=5 Ray (z-ai/glm-5.3-flash, study 2026-11-05_21-29-57) |
| 2026-11-06 05:55:21 CET | 74.5787 | 1.9551 | SkillOpt glm_lite (z-ai/glm-5.3-flash optimizer+target, lite init, 2 epochs, n_jobs=5, skillopt_results/glm_lite) |
| 2026-11-06 11:15:50 CET | 74.3909 | 0.1878 | run test_glm_lite_best: skills-test, 33 tasks, SkillOpt glm_lite best skill (step 2), n_jobs=5 Ray (z-ai/glm-5.3-flash, study 2026-11-06_10-49-25) |
| 2026-11-17 21:13:14 CET | 73.2123 | 1.1786 | H11 check: 10 train tasks x 3 conditions (no skill, lite, glm_lite best), answer repair + retry from original prompt, n_jobs=5 (z-ai/glm-5.3-flash via Relace, task_results/2026-11-17_check_answer_repair/2026-11-17_19-43-09_study) |
| 2026-11-18 17:22:08 CET | 70.3218 | 2.8905 | C4 pilot: MetaSkill-Evolve 1 iteration, K_max 2, lite init, own H11 val cache (z-ai/glm-5.3-flash, skillopt_results/c4_pilot) |
| 2026-11-18 18:14:42 CET | 70.3109 | 0.0109 | C4 think-tag probe: 4 short GLM copy calls (z-ai/glm-5.3-flash) |
| 2026-11-18 19:21:51 CET | 70.0315 | 0.2794 | H12 live check: 5 train tasks, lite skill, H11+H12 (z-ai/glm-5.3-flash, task_results/2026-11-18_check_h12) |
| 2026-11-19 06:17:48 CET | 64.0746 | 5.9569 | C4 run: MetaSkill-Evolve 5 iterations, K_max 2, lite init, H11+H12 (z-ai/glm-5.3-flash, skillopt_results/c4) |
| 2026-11-19 15:42:16 CET | 63.4155 | 0.6591 | C4 held-out test: metaskill (n0006) on webmall_skills_test, 33 tasks, H11+H12 (z-ai/glm-5.3-flash, task_results/2026-11-19_14-21-14_...-skill-metaskill-on-webmall-skills-test-ax-m) |
| 2026-11-19 17:22:51 CET | 62.5289 | 0.8866 | C1 re-run under H11+H12: no skill on webmall_skills_test, 33 tasks (z-ai/glm-5.3-flash, task_results) |
| 2026-11-19 18:51:46 CET | 61.9754 | 0.5535 | C2 re-run under H11+H12: lite skill on webmall_skills_test, 33 tasks (z-ai/glm-5.3-flash, task_results) |
| 2026-11-19 19:11:14 CET | 61.8424 | 0.1330 | C2 test re-run: relaunch of 2 sleep-killed tasks (EndToEnd_Task7, Find_Compatible_Products_Task1), lite, H11+H12 (z-ai/glm-5.3-flash, task_results/2026-11-19_17-22-56_...) |
| 2026-11-20 02:18:32 CET | 58.5867 | 3.2557 | SkillOpt glm_lite_h12: C3 re-run under H11+H12 (z-ai/glm-5.3-flash optimizer+target, lite init, 2 epochs, n_jobs=5, skillopt_results/glm_lite_h12) |
| 2026-11-20 03:12:32 CET | 57.9551 | 0.6316 | C3 test under H11+H12: skillopt_lite (glm_lite_h12 best v0003) on webmall_skills_test, 33 tasks (z-ai/glm-5.3-flash, task_results) |
| 2026-11-20 13:31:18 CET | 57.9514 | 0.0037 | OpenRouter /api/v1/models + /endpoints lookup for second-model choice (no inference) |
| 2026-11-20 14:08:47 CET | 57.9375 | 0.0139 | Qwen3.7-Flash pilot: 5 train tasks, lite skill, H11+H12, n_jobs=5 (qwen/qwen3.7-flash, task_results/2026-11-20_pilot_qwen37) |
| 2026-11-20 15:20:38 CET | 57.6567 | 0.2808 | Qwen C1 test under H11+H12: no skill on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results) |
| 2026-11-20 15:49:56 CET | 57.3796 | 0.2771 | Qwen C2 test under H11+H12: lite skill on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results) |
| 2026-11-20 22:08:54 CET | 55.5065 | 1.8731 | SkillOpt qwen37_lite: Qwen C3 training under H11+H12, lite seed, 2 epochs x 2 steps, mixed gate, n_jobs=5 (qwen/qwen3.7-flash, skillopt_results/qwen37_lite) |
| 2026-11-20 22:41:06 CET | 55.1938 | 0.3127 | Qwen C3 test under H11+H12: skillopt_lite_qwen37 (qwen37_lite best) on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results) |
| 2026-11-21 04:08:03 CET | 52.5389 | 2.6549 | MetaSkill-Evolve c4_qwen37: Qwen C4 training under H11+H12, lite seed, 5 iterations, k_max 2, H 2, n_jobs=5 (qwen/qwen3.7-flash, skillopt_results/c4_qwen37) |
| 2026-11-21 04:45:40 CET | 52.1976 | 0.3413 | Qwen C4 test under H11+H12: metaskill_qwen37 (c4_qwen37 best) on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results) |
| 2026-11-21 12:43:21 CET | 51.3766 | 0.8210 | GLM C1 test repeat (round 2 3 of 3) under H11+H12: none on webmall_skills_test, 33 tasks (z-ai/glm-5.3-flash, task_results/2026-11-21_test_repeats) |
| 2026-11-21 13:54:16 CET | 50.7636 | 0.6130 | GLM C2 test repeat (round 2 3 of 3) under H11+H12: lite on webmall_skills_test, 33 tasks (z-ai/glm-5.3-flash, task_results/2026-11-21_test_repeats) |
| 2026-11-21 15:03:14 CET | 50.0556 | 0.7080 | GLM C3 test repeat (round 2 3 of 3) under H11+H12: skillopt_lite on webmall_skills_test, 33 tasks (z-ai/glm-5.3-flash, task_results/2026-11-21_test_repeats) |
| 2026-11-21 16:12:24 CET | 49.3367 | 0.7189 | GLM C4 test repeat (round 2 3 of 3) under H11+H12: metaskill on webmall_skills_test, 33 tasks (z-ai/glm-5.3-flash, task_results/2026-11-21_test_repeats) |
| 2026-11-21 16:43:57 CET | 49.0635 | 0.2732 | Qwen C1 test repeat (round 2 3 of 3) under H11+H12: none on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results/2026-11-21_test_repeats) |
| 2026-11-21 17:21:55 CET | 48.7322 | 0.3313 | Qwen C2 test repeat (round 2 3 of 3) under H11+H12: lite on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results/2026-11-21_test_repeats) |
| 2026-11-21 17:56:44 CET | 48.4200 | 0.3122 | Qwen C3 test repeat (round 2 3 of 3) under H11+H12: skillopt_lite_qwen37 on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results/2026-11-21_test_repeats) |
| 2026-11-21 18:39:00 CET | 48.0663 | 0.3537 | Qwen C4 test repeat (round 2 3 of 3) under H11+H12: metaskill_qwen37 on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results/2026-11-21_test_repeats) |
| 2026-11-21 19:39:51 CET | 47.2270 | 0.8393 | GLM C1 test repeat (round 3 of 3) under H11+H12: none on webmall_skills_test, 33 tasks (z-ai/glm-5.3-flash, task_results/2026-11-21_test_repeats) |
| 2026-11-21 20:42:00 CET | 46.5479 | 0.6791 | GLM C2 test repeat (round 3 of 3) under H11+H12: lite on webmall_skills_test, 33 tasks (z-ai/glm-5.3-flash, task_results/2026-11-21_test_repeats) |
| 2026-11-21 22:03:56 CET | 45.7399 | 0.8080 | GLM C3 test repeat (round 3 of 3) under H11+H12: skillopt_lite on webmall_skills_test, 33 tasks (z-ai/glm-5.3-flash, task_results/2026-11-21_test_repeats) |
| 2026-11-21 22:57:34 CET | 45.1378 | 0.6021 | GLM C4 test repeat (round 3 of 3) under H11+H12: metaskill on webmall_skills_test, 33 tasks (z-ai/glm-5.3-flash, task_results/2026-11-21_test_repeats) |
| 2026-11-21 23:28:38 CET | 44.8775 | 0.2603 | Qwen C1 test repeat (round 3 of 3) under H11+H12: none on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results/2026-11-21_test_repeats) |
| 2026-11-22 00:03:02 CET | 44.5947 | 0.2828 | Qwen C2 test repeat (round 3 of 3) under H11+H12: lite on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results/2026-11-21_test_repeats) |
| 2026-11-22 00:37:02 CET | 44.2848 | 0.3099 | Qwen C3 test repeat (round 3 of 3) under H11+H12: skillopt_lite_qwen37 on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results/2026-11-21_test_repeats) |
| 2026-11-22 01:13:51 CET | 43.9564 | 0.3284 | Qwen C4 test repeat (round 3 of 3) under H11+H12: metaskill_qwen37 on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results/2026-11-21_test_repeats) |
| 2026-11-24 20:35:49 CET | 42.2341 | 1.7223 | SkillOpt qwen37_blank: Qwen C3 blank-seed training under H11+H12 (c3_qwen37.yaml, skill_init blank, qwen/qwen3.7-flash, skillopt_results/qwen37_blank) |
| 2026-11-24 21:08:00 CET | 41.9364 | 0.2977 | Qwen C3 blank-seed test under H11+H12: skillopt_blank_qwen37 (qwen37_blank best) on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results) |
| 2026-11-25 02:51:48 CET | 39.0921 | 2.8443 | MetaSkill-Evolve c4_qwen37_blank: Qwen C4 blank-seed training under H11+H12 (c4_qwen37.yaml, skill_init blank, qwen/qwen3.7-flash, skillopt_results/c4_qwen37_blank) |
| 2026-11-25 03:30:14 CET | 38.7619 | 0.3302 | Qwen C4 blank-seed test under H11+H12: metaskill_blank_qwen37 (c4_qwen37_blank best) on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results) |
| 2026-11-26 04:39:26 CET | 35.3614 | 3.4005 | SkillOpt glm_blank_h12: GLM C3 blank-seed training under H11+H12 (c3.yaml + n_jobs 5, cache rollout_cache_h12, skill_init blank, z-ai/glm-5.3-flash, skillopt_results/glm_blank_h12) |
| 2026-11-26 05:30:00 CET | 34.8306 | 0.5308 | GLM C3 blank-seed test under H11+H12: skillopt_blank (glm_blank_h12 best) on webmall_skills_test, 33 tasks (z-ai/glm-5.3-flash, task_results) |
| 2026-11-26 16:59:59 CET | 27.8091 | 7.0215 | MetaSkill-Evolve c4_blank: GLM C4 blank-seed training under H11+H12 (c4.yaml, skill_init blank, z-ai/glm-5.3-flash, skillopt_results/c4_blank) |
| 2026-11-26 18:08:39 CET | 27.0151 | 0.7940 | GLM C4 blank-seed test under H11+H12: metaskill_blank (c4_blank best) on webmall_skills_test, 33 tasks (z-ai/glm-5.3-flash, task_results) |
| 2026-11-27 11:14:53 CET | 26.5709 | 0.4442 | GLM C3 blank-seed test repeat (round 2 of 3) under H11+H12: skillopt_blank on webmall_skills_test, 33 tasks (z-ai/glm-5.3-flash, task_results/2026-11-27_blank_test_repeats) |
| 2026-11-27 12:11:06 CET | 25.9037 | 0.6672 | GLM C4 blank-seed test repeat (round 2 of 3) under H11+H12: metaskill_blank on webmall_skills_test, 33 tasks (z-ai/glm-5.3-flash, task_results/2026-11-27_blank_test_repeats) |
| 2026-11-27 12:51:49 CET | 25.5662 | 0.3375 | Qwen C3 blank-seed test repeat (round 2 of 3) under H11+H12: skillopt_blank_qwen37 on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results/2026-11-27_blank_test_repeats) |
| 2026-11-27 13:43:35 CET | 25.2138 | 0.3524 | Qwen C4 blank-seed test repeat (round 2 of 3) under H11+H12: metaskill_blank_qwen37 on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results/2026-11-27_blank_test_repeats) |
| 2026-11-27 14:38:08 CET | 24.6110 | 0.6028 | GLM C3 blank-seed test repeat (round 3 of 3) under H11+H12: skillopt_blank on webmall_skills_test, 33 tasks (z-ai/glm-5.3-flash, task_results/2026-11-27_blank_test_repeats) |
| 2026-11-27 15:31:45 CET | 23.8498 | 0.7612 | GLM C4 blank-seed test repeat (round 3 of 3) under H11+H12: metaskill_blank on webmall_skills_test, 33 tasks (z-ai/glm-5.3-flash, task_results/2026-11-27_blank_test_repeats) |
| 2026-11-27 16:06:25 CET | 23.5232 | 0.3266 | Qwen C3 blank-seed test repeat (round 3 of 3) under H11+H12: skillopt_blank_qwen37 on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results/2026-11-27_blank_test_repeats) |
| 2026-11-27 16:43:19 CET | 23.1764 | 0.3468 | Qwen C4 blank-seed test repeat (round 3 of 3) under H11+H12: metaskill_blank_qwen37 on webmall_skills_test, 33 tasks (qwen/qwen3.7-flash, task_results/2026-11-27_blank_test_repeats) |
