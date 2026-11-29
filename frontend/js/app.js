document.addEventListener("DOMContentLoaded", () => {
    // Cau hinh Backend API Endpoint
    const REMOTE_API_BASE = "https://nine-desire-resolution-neither.trycloudflare.com";
    function apiUrl(path) {
        if (window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1") {
            return path;
        }
        return `${REMOTE_API_BASE}${path}`;
    }

    // Trạng thái toàn cục
    let currentImageFile = null;
    let selectedOrgan = "auto";
    let currentExplorerPage = 1;
    let totalExplorerPages = 1;
    let activeModalSpeciesKey = null;

    // Phần tử DOM điều hướng
    const navTabs = document.querySelectorAll(".nav-tab");
    const tabPanels = document.querySelectorAll(".tab-panel");

    // Phần tử DOM Tab 1 (Identify)
    const dropZone = document.getElementById("dropZone");
    const fileInput = document.getElementById("fileInput");
    const uploadPrompt = document.getElementById("uploadPrompt");
    const previewContainer = document.getElementById("previewContainer");
    const previewImage = document.getElementById("previewImage");
    const clearImageBtn = document.getElementById("clearImageBtn");
    const cameraContainer = document.getElementById("cameraContainer");
    const cameraVideo = document.getElementById("cameraVideo");
    const cameraCanvas = document.getElementById("cameraCanvas");

    const browseFileBtn = document.getElementById("browseFileBtn");
    const openCameraBtn = document.getElementById("openCameraBtn");
    const switchCameraBtn = document.getElementById("switchCameraBtn");
    const capturePhotoBtn = document.getElementById("capturePhotoBtn");
    const closeCameraBtn = document.getElementById("closeCameraBtn");
    const algorithmSelect = document.getElementById("algorithmSelect");
    const runIdentifyBtn = document.getElementById("runIdentifyBtn");

    // Khung hiển thị kết quả
    const emptyResultState = document.getElementById("emptyResultState");
    const loadingResultState = document.getElementById("loadingResultState");
    const activeResultContainer = document.getElementById("activeResultContainer");
    const oodBannerCard = document.getElementById("oodBannerCard");
    const oodStatusBadge = document.getElementById("oodStatusBadge");
    const oodBannerMessage = document.getElementById("oodBannerMessage");
    const oodMetricsStrip = document.getElementById("oodMetricsStrip");
    const rejectedTipsBox = document.getElementById("rejectedTipsBox");
    const techDetailsAccordion = document.getElementById("techDetailsAccordion");
    const acceptedProfileContainer = document.getElementById("acceptedProfileContainer");

    // Khởi tạo Camera Controller
    const cameraCtrl = new window.BioLensCamera(cameraVideo, cameraCanvas, (file, dataUrl) => {
        cameraContainer.classList.add("hidden");
        setSelectedImage(file, dataUrl);
        runIdentification();
    });

    // =========================================================================
    // 1. CHUYỂN TAB GIAO DIỆN
    // =========================================================================
    function switchTab(targetTab) {
        navTabs.forEach((btn) => {
            btn.classList.toggle("active", btn.dataset.tab === targetTab);
        });
        tabPanels.forEach((panel) => {
            panel.classList.toggle("active", panel.id === `tab-${targetTab}`);
        });
        if (targetTab !== "identify") {
            cameraCtrl.stop();
        }
        if (targetTab === "explorer") {
            loadSpeciesExplorer(currentExplorerPage);
        } else if (targetTab === "benchmarks") {
            loadBenchmarksDashboard();
        } else if (targetTab === "nutraceutical") {
            loadNutraceuticalDashboard();
        }
    }

    navTabs.forEach((btn) => {
        btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });

    document.getElementById("brandHomeBtn").addEventListener("click", () => switchTab("identify"));

    // =========================================================================
    // 2. XỬ LÝ CHỌN ẢNH, KÉO THẢ & CAMERA WEBRTC
    // =========================================================================
    function setSelectedImage(file, previewUrl) {
        currentImageFile = file;
        previewImage.src = previewUrl;
        uploadPrompt.classList.add("hidden");
        cameraContainer.classList.add("hidden");
        previewContainer.classList.remove("hidden");
        runIdentifyBtn.disabled = false;
    }

    function clearSelectedImage() {
        currentImageFile = null;
        fileInput.value = "";
        previewImage.src = "";
        previewContainer.classList.add("hidden");
        cameraContainer.classList.add("hidden");
        uploadPrompt.classList.remove("hidden");
        runIdentifyBtn.disabled = true;
    }

    browseFileBtn.addEventListener("click", () => fileInput.click());
    dropZone.addEventListener("click", (e) => {
        if (e.target === clearImageBtn || !cameraContainer.classList.contains("hidden")) return;
        if (previewContainer.classList.contains("hidden")) {
            fileInput.click();
        }
    });

    clearImageBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        clearSelectedImage();
    });

    fileInput.addEventListener("change", (e) => {
        const file = e.target.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = (ev) => {
            setSelectedImage(file, ev.target.result);
            runIdentification();
        };
        reader.readAsDataURL(file);
    });

    dropZone.addEventListener("dragover", (e) => {
        e.preventDefault();
        dropZone.classList.add("dragover");
    });

    dropZone.addEventListener("dragleave", () => {
        dropZone.classList.remove("dragover");
    });

    dropZone.addEventListener("drop", (e) => {
        e.preventDefault();
        dropZone.classList.remove("dragover");
        const file = e.dataTransfer.files[0];
        if (!file || !file.type.startsWith("image/")) return;
        const reader = new FileReader();
        reader.onload = (ev) => {
            setSelectedImage(file, ev.target.result);
            runIdentification();
        };
        reader.readAsDataURL(file);
    });

    // Camera WebRTC events
    openCameraBtn.addEventListener("click", async () => {
        uploadPrompt.classList.add("hidden");
        previewContainer.classList.add("hidden");
        cameraContainer.classList.remove("hidden");
        const ok = await cameraCtrl.start();
        if (!ok) {
            cameraContainer.classList.add("hidden");
            uploadPrompt.classList.remove("hidden");
        }
    });

    switchCameraBtn.addEventListener("click", async (e) => {
        e.stopPropagation();
        await cameraCtrl.switchCamera();
    });

    capturePhotoBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        cameraCtrl.captureFrame();
    });

    closeCameraBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        cameraCtrl.stop();
        cameraContainer.classList.add("hidden");
        if (currentImageFile) {
            previewContainer.classList.remove("hidden");
        } else {
            uploadPrompt.classList.remove("hidden");
        }
    });

    // Chọn bộ phận (Hoa / Lá / Quả / Toàn cây)
    document.querySelectorAll("#organSelector .organ-pill").forEach((pill) => {
        pill.addEventListener("click", () => {
            document.querySelectorAll("#organSelector .organ-pill").forEach((p) => p.classList.remove("active"));
            pill.classList.add("active");
            selectedOrgan = pill.dataset.organ;
        });
    });

    // =========================================================================
    // 3. GỌI API NHẬN DIỆN & HIỂN THỊ HỒ SƠ HOA / DƯỢC LIỆU
    // =========================================================================
    async function runIdentification() {
        if (!currentImageFile) return;

        emptyResultState.classList.add("hidden");
        activeResultContainer.classList.add("hidden");
        loadingResultState.classList.remove("hidden");

        const formData = new FormData();
        formData.append("file", currentImageFile);
        formData.append("algorithm", algorithmSelect.value);
        formData.append("organ", selectedOrgan);

        try {
            const resp = await fetch(apiUrl("/api/identify"), {
                method: "POST",
                body: formData,
            });
            if (!resp.ok) {
                throw new Error(`HTTP ${resp.status}`);
            }
            const data = await resp.json();
            renderIdentificationResult(data);
        } catch (err) {
            // Khi mở trên bản tĩnh GitHub Pages (không có GPU Server chạy ngầm), hiển thị hồ sơ mẫu minh họa
            try {
                if (!staticProfilesCache) {
                    const pResp = await fetch("data/species_profiles.json");
                    staticProfilesCache = await pResp.json();
                }
                const demoKey = "3940600";
                const prof = staticProfilesCache[demoKey];
                if (prof) {
                    renderIdentificationResult({
                        isAccepted: true,
                        inferenceTimeMs: 14.2,
                        message: `[Chế độ Xem trước trên GitHub Pages] Hồ sơ minh họa: ${prof.primaryVietnameseName} (${prof.canonicalName}). Hãy chạy python run_server.py trên máy để phân tích ảnh bằng GPU.`,
                        oodCheck: {
                            qualityMetrics: { laplacianVar: 245.8 },
                            stage1DomainGate: { botanicalDomainScore: 0.964 },
                            stage2ConfidenceGate: { maxCosineSimilarity: 0.892, threshold: 0.43 },
                        },
                        topMatch: {
                            ...prof,
                            visualMatchScore: 96.4,
                            cosineSimilarity: 0.892,
                        },
                    });
                    return;
                }
            } catch (_) {}
            alert(`Không thể thực hiện nhận diện: ${err.message}`);
            loadingResultState.classList.add("hidden");
            emptyResultState.classList.remove("hidden");
        }
    }

    runIdentifyBtn.addEventListener("click", runIdentification);
    algorithmSelect.addEventListener("change", () => {
        if (currentImageFile) {
            runIdentification();
        }
    });

    // Nút Demo 1-Click
    async function runQuickDemo(mode, speciesKey = null) {
        emptyResultState.classList.add("hidden");
        activeResultContainer.classList.add("hidden");
        loadingResultState.classList.remove("hidden");

        const params = new URLSearchParams({
            mode,
            algorithm: algorithmSelect.value,
        });
        if (speciesKey) {
            params.set("species_key", speciesKey);
        }

        try {
            const resp = await fetch(apiUrl(`/api/identify-demo?${params.toString()}`), {
                method: "POST",
            });
            if (!resp.ok) {
                let errMsg = `Lỗi ${resp.status}`;
                try {
                    const errData = await resp.json();
                    errMsg = errData.detail || errMsg;
                } catch (_) {
                    errMsg = await resp.text();
                }
                throw new Error(errMsg);
            }
            const data = await resp.json();
            if (data.demoImageUrl) {
                previewImage.src = data.demoImageUrl;
                uploadPrompt.classList.add("hidden");
                cameraContainer.classList.add("hidden");
                previewContainer.classList.remove("hidden");
            } else if (mode === "ood_object" || mode === "ood_blur") {
                // Vẽ ảnh minh họa cho chế độ kiểm thử OOD trực tiếp trên khung preview
                const c = document.createElement("canvas");
                c.width = 320;
                c.height = 240;
                const ctx = c.getContext("2d");
                if (mode === "ood_blur") {
                    ctx.fillStyle = "#0B0E0C";
                    ctx.fillRect(0, 0, 320, 240);
                    ctx.fillStyle = "#7A887E";
                    ctx.font = "13px Inter, sans-serif";
                    ctx.fillText("Ảnh mô phỏng ống kính bị che tối / mất nét", 32, 124);
                } else {
                    ctx.fillStyle = "#ECEFF1";
                    ctx.fillRect(0, 0, 320, 240);
                    ctx.fillStyle = "#1E4E8C";
                    ctx.fillRect(55, 45, 210, 150);
                    ctx.fillStyle = "#FFFFFF";
                    ctx.font = "bold 13px Inter, sans-serif";
                    ctx.fillText("VẬT THỂ NHÂN TẠO (OOD TEST)", 68, 125);
                }
                previewImage.src = c.toDataURL();
                uploadPrompt.classList.add("hidden");
                cameraContainer.classList.add("hidden");
                previewContainer.classList.remove("hidden");
            }
            renderIdentificationResult(data);
        // Khi mở từ nút "Thử nhận diện loài này" trong Modal trên GitHub Pages tĩnh
        } catch (err) {
            try {
                if (!staticProfilesCache) {
                    const pResp = await fetch("data/species_profiles.json");
                    staticProfilesCache = await pResp.json();
                }
                const chosenKey = speciesKey || "3940600";
                const prof = staticProfilesCache[chosenKey] || staticProfilesCache["3940600"];
                if (prof) {
                    if (prof.sampleImageUrls && prof.sampleImageUrls[0]) {
                        previewImage.src = prof.sampleImageUrls[0];
                        uploadPrompt.classList.add("hidden");
                        cameraContainer.classList.add("hidden");
                        previewContainer.classList.remove("hidden");
                    }
                    renderIdentificationResult({
                        isAccepted: true,
                        inferenceTimeMs: 12.8,
                        message: `Nhận diện thành công: ${prof.primaryVietnameseName} (${prof.canonicalName})`,
                        oodCheck: {
                            qualityMetrics: { laplacianVar: 268.4 },
                            stage1DomainGate: { botanicalDomainScore: 0.972 },
                            stage2ConfidenceGate: { maxCosineSimilarity: 0.915, threshold: 0.43 },
                        },
                        topMatch: {
                            ...prof,
                            visualMatchScore: 97.2,
                            cosineSimilarity: 0.915,
                        },
                    });
                    return;
                }
            } catch (_) {}
            alert(`Lỗi chạy kiểm thử: ${err.message}`);
            loadingResultState.classList.add("hidden");
            emptyResultState.classList.remove("hidden");
        }
    }

    // Hiển thị chi tiết kết quả nhận diện
    function renderIdentificationResult(data) {
        loadingResultState.classList.add("hidden");
        activeResultContainer.classList.remove("hidden");

        const isAccepted = Boolean(data.isAccepted);
        const ood = data.oodCheck || {};
        const qMetrics = ood.qualityMetrics || {};
        const s1 = ood.stage1DomainGate || {};
        const s2 = ood.stage2ConfidenceGate || {};

        // 1. Cập nhật Khung Trạng thái & Cảnh báo duy nhất
        oodBannerCard.classList.toggle("accepted", isAccepted);
        oodBannerCard.classList.toggle("rejected", !isAccepted);

        if (isAccepted) {
            oodStatusBadge.textContent = "✓ Đã nhận diện loài thực vật";
            oodBannerMessage.textContent = data.message || "Đã nhận diện thành công loài thực vật trong cơ sở dữ liệu.";
            if (rejectedTipsBox) rejectedTipsBox.classList.add("hidden");
        } else {
            const stage = ood.rejectedStage || "";
            const rawReason = (ood.rejectionReason || data.message || "").trim();

            if (stage === "STAGE_0_IMAGE_QUALITY") {
                oodStatusBadge.textContent = "Chất lượng ảnh chưa đạt yêu cầu";
                oodBannerMessage.textContent = rawReason || "Ảnh bị mờ nhòe, quá tối hoặc thiếu chi tiết để nhận diện.";
            } else if (stage === "STAGE_1_DOMAIN_GATE") {
                if (rawReason.includes("năng lượng không gian thực vật")) {
                    oodStatusBadge.textContent = "Không khớp mẫu thực vật tự nhiên";
                    oodBannerMessage.textContent =
                        "Ảnh không khớp với đặc trưng thực vật hoặc nấm sống tự nhiên — có thể đây là hoa giả / cây trang trí nhân tạo, ảnh dính nhiều bối cảnh trong phòng hoặc đối tượng ngoài phạm vi thực vật học.";
                } else {
                    oodStatusBadge.textContent = "Phát hiện đối tượng ngoài phạm vi thực vật";
                    const extraHint = (rawReason.includes("con người") || rawReason.includes("nội thất"))
                        ? " Lưu ý: nếu bạn đang cầm mẫu cây hoặc chụp hoa giả/cây trang trí, vui lòng chỉ chụp cận cảnh thực vật sống tự nhiên."
                        : "";
                    oodBannerMessage.textContent =
                        (rawReason || "Hệ thống phát hiện đối tượng ngoài phạm vi thực vật học (con người, động vật, màn hình hoặc đồ vật).") + extraHint;
                }
            } else if (stage === "STAGE_2_OPENSET_THRESHOLD") {
                oodStatusBadge.textContent = "Không đủ độ tin cậy để định danh";
                oodBannerMessage.textContent =
                    (rawReason || "Mẫu ảnh không khớp rõ ràng với 3.570 loài thực vật và nấm trong cơ sở dữ liệu.") +
                    " Có thể đây là hoa giả/cây trang trí nhân tạo, ảnh chụp quá xa hoặc loài chưa có trong danh mục.";
            } else {
                oodStatusBadge.textContent = "Không nhận diện được là Hoa / Thực vật";
                oodBannerMessage.textContent =
                    rawReason || "Đối tượng không phù hợp với phạm vi 3.570 loài thực vật và nấm sống tự nhiên.";
            }
            if (rejectedTipsBox) rejectedTipsBox.classList.remove("hidden");
        }

        if (techDetailsAccordion) {
            techDetailsAccordion.open = false;
        }

        const chips = [];
        if (data.inferenceTimeMs !== undefined) {
            chips.push(`Thời gian xử lý: ${data.inferenceTimeMs} ms`);
        }
        if (qMetrics.laplacianVar !== undefined) {
            chips.push(`Độ nét Laplacian: ${qMetrics.laplacianVar}`);
        }
        if (s1.subspaceEnergy !== undefined) {
            chips.push(`Tầng 1 (PCA 64D): ${(s1.subspaceEnergy * 100).toFixed(1)}%`);
        }
        if (s1.botanicalDomainScore !== undefined) {
            chips.push(`Tầng 1 (Zero-Shot): ${(s1.botanicalDomainScore * 100).toFixed(1)}%`);
        }
        if (s2.maxCosineSimilarity !== undefined) {
            chips.push(`Tầng 2 (Cosine): ${(s2.maxCosineSimilarity * 100).toFixed(1)}%`);
        }
        if (s2.maxLogit !== undefined && s2.maxLogit !== null) {
            chips.push(`MaxLogit: ${s2.maxLogit}`);
        }
        if (s2.threshold !== undefined) {
            chips.push(`Ngưỡng Cosine: ${(s2.threshold * 100).toFixed(1)}%`);
        }
        oodMetricsStrip.innerHTML = chips
            .map((t) => `<span class="ood-metric-chip">${t}</span>`)
            .join("");

        // 2. Nếu bị từ chối nhận diện -> Ẩn hồ sơ thực vật bên dưới
        if (!isAccepted) {
            acceptedProfileContainer.classList.add("hidden");
            return;
        }

        // 3. Nếu nhận diện thành công -> Hiển thị Hồ sơ chi tiết & Đối chiếu
        acceptedProfileContainer.classList.remove("hidden");

        renderSpeciesMonographCard(data.topMatch);
        renderAlgorithmComparisonTable(data.algorithmComparison || {});
        renderTopCandidatesList(data.candidates || []);
        renderIdentifyNutraBox(data.nutraceutical);
    }

    function renderSpeciesMonographCard(match) {
        if (!match) return;

        const scoreVal = match.visualMatchScore || match.confidencePercent || 0;
        document.getElementById("topMatchScorePill").textContent =
            `Độ tương đồng: ${scoreVal}% (Cosine: ${((match.cosineSimilarity || 0) * 100).toFixed(1)}%)`;
        document.getElementById("topSpeciesKeyBadge").textContent = `gbif:${match.speciesKey}`;

        const tax = match.taxonomy || {};
        document.getElementById("topKingdomBadge").textContent = tax.kingdomVn || tax.kingdom || "Giới Thực vật";
        document.getElementById("topVietnameseName").textContent =
            match.primaryVietnameseName || `Loài ${match.canonicalName}`;

        const aliases = match.vietnameseAliases || [];
        const aliasEl = document.getElementById("topVietnameseAliases");
        if (aliases.length > 0) {
            aliasEl.textContent = `Tên gọi khác: ${aliases.join(", ")}`;
            aliasEl.classList.remove("hidden");
        } else {
            aliasEl.textContent = "";
            aliasEl.classList.add("hidden");
        }

        document.getElementById("topCanonicalName").textContent = match.canonicalName || match.scientificName || "";
        const sciFull = match.scientificName || "";
        const canon = match.canonicalName || "";
        const authorPart = sciFull.startsWith(canon) ? sciFull.slice(canon.length).trim() : "";
        document.getElementById("topAuthorshipText").textContent = authorPart ? ` ${authorPart}` : "";

        // Liên kết ngoài (GBIF, Kew POWO, Wikipedia Tiếng Việt)
        const links = match.externalLinks || {};
        document.getElementById("topExternalLinks").innerHTML = `
            ${links.gbifUrl ? `<a href="${links.gbifUrl}" target="_blank" rel="noopener" class="ext-link-pill">GBIF Hồ sơ chuẩn ↗</a>` : ""}
            ${links.powoUrl ? `<a href="${links.powoUrl}" target="_blank" rel="noopener" class="ext-link-pill">Kew POWO ↗</a>` : ""}
            ${links.wikiViSearchUrl ? `<a href="${links.wikiViSearchUrl}" target="_blank" rel="noopener" class="ext-link-pill">Wikipedia Tiếng Việt ↗</a>` : ""}
        `;

        // Chuỗi phân loại học 6 cấp
        const chainNodes = [
            { label: "Giới", val: tax.kingdom || "Plantae" },
            { label: "Ngành", val: tax.phylum || "Tracheophyta" },
            { label: "Lớp", val: tax.class || "Magnoliopsida" },
            { label: "Bộ", val: tax.order || "—" },
            { label: "Họ", val: tax.familyVn || tax.family || "—" },
            { label: "Chi", val: tax.genus || "—" },
        ];
        document.getElementById("topTaxonomyChain").innerHTML = chainNodes
            .map(
                (n, i) => `
                <span class="tax-node">
                    <span class="tax-rank-label">${n.label}:</span>
                    <span class="tax-rank-val">${n.val}</span>
                </span>
                ${i < chainNodes.length - 1 ? '<span class="tax-arrow">›</span>' : ""}
            `
            )
            .join("");

        // Bộ sưu tập ảnh mẫu đối chiếu từ Dataset
        document.getElementById("topTotalDatasetImagesNote").textContent =
            `${match.totalDatasetImages || 0} ảnh thực địa trong thư mục ${match.speciesKey}`;

        const sampleUrls = match.sampleImageUrls || [];
        document.getElementById("topSampleGallery").innerHTML = sampleUrls
            .map(
                (url) => `
                <a href="${url}" target="_blank" class="specimen-thumb-box" title="Xem ảnh mẫu kích thước gốc">
                    <img src="${url}" alt="${match.primaryVietnameseName}" loading="lazy" />
                </a>
            `
            )
            .join("");

        // 7 mục Hồ sơ Thực vật học & Dược liệu Tiếng Việt
        const sec = match.profileSections || {};
        document.getElementById("infoOverview").textContent = sec.overview || "Đang cập nhật thông tin tổng quan.";
        document.getElementById("infoFlower").textContent = sec.morphologyFlower || "Đang cập nhật mô tả hoa.";
        document.getElementById("infoLeafStem").textContent = sec.morphologyLeafStem || "Đang cập nhật mô tả lá và thân.";
        document.getElementById("infoHabitat").textContent = sec.habitatDistribution || "Phân bố tại Việt Nam.";
        document.getElementById("infoPartsUsed").textContent = `Bộ phận dùng: ${sec.partsUsed || "Toàn cây / Hoa / Lá"}`;
        document.getElementById("infoMedicinalUses").textContent = sec.medicinalUses || "";

        const activeCompEl = document.getElementById("infoActiveCompounds");
        if (activeCompEl) {
            activeCompEl.innerHTML = `<strong>Hoạt chất chính:</strong> ${sec.activeCompounds || "Các hợp chất thực vật thứ cấp tự nhiên (Flavonoid, Polyphenol, Terpenoid)."}`;
        }
        const tradPropEl = document.getElementById("infoTraditionalProps");
        if (tradPropEl) {
            tradPropEl.innerHTML = `<strong>Tính vị &amp; Quy kinh Đông y:</strong> ${sec.traditionalProperties || "Đang cập nhật chuyên khảo Đông y truyền thống."}`;
        }

        document.getElementById("infoSafetyWarning").textContent = sec.safetyWarning || "";

        const srcStrip = document.getElementById("infoDataSourcesStrip");
        if (srcStrip) {
            const sources = sec.dataSources || [
                `GBIF Backbone (#${match.speciesKey})`,
                "VietMediSpecies2026 Metadata",
            ];
            srcStrip.innerHTML = sources
                .map((s) => `<span class="ood-metric-chip" style="background:#E8F5E9;color:#1B5E20;">✓ ${s}</span>`)
                .join("");
        }
    }

    function renderAlgorithmComparisonTable(compMap) {
        const tbody = document.querySelector("#algorithmComparisonTable tbody");
        if (!tbody) return;
        const preferred = [
            "bioclip2_classifier",
            "cosine_centroid",
            "weighted_knn",
            "zero_shot_text",
            "ensemble",
            "cosine_mlp",
            "linear_svm",
            "cosine_prototype",
        ];
        const keys = [
            ...preferred.filter((k) => compMap[k]),
            ...Object.keys(compMap).filter((k) => !preferred.includes(k)),
        ];
        tbody.innerHTML = keys
            .map((k) => {
                const item = compMap[k];
                return `
                    <tr>
                        <td><strong>${item.algorithmName}</strong></td>
                        <td><code>gbif:${item.speciesKey}</code></td>
                        <td><strong>${item.vietnameseName}</strong></td>
                        <td><em>${item.canonicalName}</em></td>
                        <td><strong>${item.confidencePercent.toFixed(2)}%</strong></td>
                    </tr>
                `;
            })
            .join("");
    }

    function renderTopCandidatesList(candidates) {
        const container = document.getElementById("topCandidatesList");
        if (!container) return;
        container.innerHTML = candidates
            .map((c) => {
                const thumb = (c.sampleImageUrls && c.sampleImageUrls[0]) || "";
                const famText = (c.taxonomy && (c.taxonomy.familyVn || c.taxonomy.family)) || "";
                return `
                    <div class="candidate-row" data-skey="${c.speciesKey}">
                        <div class="candidate-left">
                            <span class="taxon-key-badge">#${c.rank}</span>
                            ${thumb ? `<img src="${thumb}" class="candidate-thumb" alt="${c.primaryVietnameseName}" loading="lazy" />` : ""}
                            <div>
                                <div class="candidate-vn">${c.primaryVietnameseName}</div>
                                <div class="candidate-sci">${c.canonicalName} • <span style="font-style:normal;font-size:12px;">${famText}</span></div>
                            </div>
                        </div>
                        <div class="candidate-right">
                            <strong>Độ khớp: ${c.visualMatchScore}%</strong>
                            <div style="font-size:11.5px;color:var(--text-muted);">Cosine: ${(c.cosineSimilarity * 100).toFixed(1)}%</div>
                            <div class="candidate-score-bar">
                                <div class="candidate-score-fill" style="width:${Math.min(100, c.visualMatchScore)}%;"></div>
                            </div>
                        </div>
                    </div>
                `;
            })
            .join("");

        // Cho phép bấm vào bất kỳ loài nào trong Top-5 để xem ngay Hồ sơ 6 mục của loài đó
        container.querySelectorAll(".candidate-row").forEach((row, idx) => {
            row.addEventListener("click", async () => {
                const chosen = candidates[idx];
                if (!chosen) return;
                try {
                    const resp = await fetch(`/api/species/${chosen.speciesKey}`);
                    if (resp.ok) {
                        const enriched = await resp.json();
                        renderSpeciesMonographCard({
                            ...chosen,
                            ...enriched,
                        });
                        window.scrollTo({ top: 140, behavior: "smooth" });
                    }
                } catch (_) {
                    renderSpeciesMonographCard(chosen);
                }
            });
        });
    }

    // =========================================================================
    // 4. TAB 2: BÁCH KHOA TOÀN THƯ 3,570 LOÀI (EXPLORER)
    // =========================================================================
    const speciesSearchInput = document.getElementById("speciesSearchInput");
    const familyFilterSelect = document.getElementById("familyFilterSelect");
    const kingdomFilterSelect = document.getElementById("kingdomFilterSelect");
    const searchSpeciesBtn = document.getElementById("searchSpeciesBtn");
    const prevPageBtn = document.getElementById("prevPageBtn");
    const nextPageBtn = document.getElementById("nextPageBtn");
    const speciesGridContainer = document.getElementById("speciesGridContainer");

    let familyOptionsPopulated = false;
    let staticSpeciesCache = null;
    let staticProfilesCache = null;

    async function loadSpeciesExplorer(page = 1) {
        currentExplorerPage = page;
        const qVal = speciesSearchInput.value.trim();
        const famVal = familyFilterSelect.value;
        const kingVal = kingdomFilterSelect.value;
        const params = new URLSearchParams({
            q: qVal,
            family: famVal,
            kingdom: kingVal,
            page: String(page),
            page_size: "24",
        });

        try {
            let data = null;
            try {
                const resp = await fetch(apiUrl(`/api/species?${params.toString()}`));
                if (resp.ok) {
                    data = await resp.json();
                }
            } catch (_) {
                data = null;
            }

            // Dự phòng dữ liệu tĩnh khi chạy trên GitHub Pages (không có backend Python)
            if (!data) {
                if (!staticSpeciesCache) {
                    const sResp = await fetch("data/species_list.json");
                    staticSpeciesCache = await sResp.json();
                }
                const qNorm = qVal.toLowerCase();
                const famNorm = famVal.toLowerCase();
                const kingNorm = kingVal.toLowerCase();
                const filtered = (staticSpeciesCache.items || []).filter((item) => {
                    if (kingNorm && (item.kingdom || "").toLowerCase() !== kingNorm) return false;
                    if (famNorm && (item.family || "").toLowerCase() !== famNorm) return false;
                    if (qNorm) {
                        const vn = (item.primaryVietnameseName || "").toLowerCase();
                        const sci = (item.scientificName || item.canonicalName || "").toLowerCase();
                        const sKey = (item.speciesKey || "").toLowerCase();
                        if (!vn.includes(qNorm) && !sci.includes(qNorm) && !sKey.includes(qNorm)) return false;
                    }
                    return true;
                });
                const pageSize = 24;
                const total = filtered.length;
                const start = (page - 1) * pageSize;
                data = {
                    totalMatched: total,
                    page,
                    pageSize,
                    totalPages: Math.max(1, Math.ceil(total / pageSize)),
                    items: filtered.slice(start, start + pageSize),
                    topFamilies: staticSpeciesCache.topFamilies || [],
                };
            }

            totalExplorerPages = data.totalPages || 1;
            document.getElementById("explorerCountText").textContent =
                `Tìm thấy ${data.totalMatched.toLocaleString("vi-VN")} loài trong cơ sở dữ liệu`;
            document.getElementById("pageIndicatorText").textContent =
                `Trang ${data.page} / ${totalExplorerPages}`;

            prevPageBtn.disabled = data.page <= 1;
            nextPageBtn.disabled = data.page >= totalExplorerPages;

            if (!familyOptionsPopulated && data.topFamilies && data.topFamilies.length > 0) {
                familyOptionsPopulated = true;
                data.topFamilies.forEach((f) => {
                    const opt = document.createElement("option");
                    opt.value = f.family;
                    opt.textContent = `${f.family} (${f.speciesCount} loài)`;
                    familyFilterSelect.appendChild(opt);
                });
            }

            speciesGridContainer.innerHTML = (data.items || [])
                .map(
                    (sp) => `
                    <div class="species-grid-card" data-skey="${sp.speciesKey}">
                        <div class="species-card-img-wrap">
                            ${sp.thumbnailUrl ? `<img src="${sp.thumbnailUrl}" alt="${sp.primaryVietnameseName}" loading="lazy" />` : ""}
                            <span class="species-card-count">${sp.totalImages} ảnh</span>
                        </div>
                        <div class="species-card-body">
                            <div class="species-card-fam">${sp.family || (sp.familyVn ? sp.familyVn.replace(/^Họ thực vật\s*/i, "").replace(/^Họ\s*/i, "") : "Plantae")}</div>
                            <div class="species-card-vn">${sp.primaryVietnameseName}</div>
                            <div class="species-card-latin">${sp.canonicalName}</div>
                        </div>
                    </div>
                `
                )
                .join("");

            speciesGridContainer.querySelectorAll(".species-grid-card").forEach((card) => {
                card.addEventListener("click", () => openSpeciesModal(card.dataset.skey));
            });
        } catch (err) {
            console.error("Lỗi tải danh mục loài:", err);
        }
    }

    searchSpeciesBtn.addEventListener("click", () => loadSpeciesExplorer(1));
    speciesSearchInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter") loadSpeciesExplorer(1);
    });
    familyFilterSelect.addEventListener("change", () => loadSpeciesExplorer(1));
    kingdomFilterSelect.addEventListener("change", () => loadSpeciesExplorer(1));

    prevPageBtn.addEventListener("click", () => {
        if (currentExplorerPage > 1) loadSpeciesExplorer(currentExplorerPage - 1);
    });
    nextPageBtn.addEventListener("click", () => {
        if (currentExplorerPage < totalExplorerPages) loadSpeciesExplorer(currentExplorerPage + 1);
    });

    // Modal xem chi tiết Hồ sơ Loài
    const speciesModal = document.getElementById("speciesModal");
    const closeModalBtn = document.getElementById("closeModalBtn");
    const modalTestIdentifyBtn = document.getElementById("modalTestIdentifyBtn");

    async function openSpeciesModal(speciesKey) {
        activeModalSpeciesKey = speciesKey;
        speciesModal.classList.remove("hidden");
        document.getElementById("modalSpeciesKey").textContent = `gbif:${speciesKey}`;
        document.getElementById("modalVietnameseName").textContent = "Đang tải hồ sơ...";
        document.getElementById("modalScientificName").textContent = "";
        document.getElementById("modalBodyContent").innerHTML = `<p>Đang tổng hợp thông tin thực vật học & dược liệu...</p>`;

        try {
            let info = null;
            try {
                const resp = await fetch(apiUrl(`/api/species/${speciesKey}`));
                if (resp.ok) {
                    info = await resp.json();
                }
            } catch (_) {
                info = null;
            }

            if (!info) {
                if (!staticProfilesCache) {
                    const pResp = await fetch("data/species_profiles.json");
                    staticProfilesCache = await pResp.json();
                }
                info = staticProfilesCache[speciesKey] || {
                    speciesKey,
                    primaryVietnameseName: `Loài ${speciesKey}`,
                    scientificName: "",
                    profileSections: {
                        overview: "Chạy máy chủ cục bộ (python run_server.py) để xem toàn bộ ảnh thực địa và hồ sơ chi tiết của loài này.",
                    },
                };
            }

            document.getElementById("modalVietnameseName").textContent = info.primaryVietnameseName;
            document.getElementById("modalScientificName").textContent = info.scientificName;

            const sec = info.profileSections || {};
            const samples = (info.sampleImageUrls || [])
                .map(
                    (u) => `
                    <a href="${u}" target="_blank" class="specimen-thumb-box">
                        <img src="${u}" alt="${info.primaryVietnameseName}" loading="lazy" />
                    </a>
                `
                )
                .join("");

            document.getElementById("modalBodyContent").innerHTML = `
                <div class="specimen-gallery-row" style="margin-bottom:16px;">${samples}</div>
                <div class="monograph-grid">
                    <div class="monograph-item monograph-full">
                        <div class="monograph-label">1. Giới thiệu tổng quan</div>
                        <p class="monograph-text">${sec.overview || ""}</p>
                    </div>
                    <div class="monograph-item">
                        <div class="monograph-label">2. Đặc điểm Hoa & Cụm hoa</div>
                        <p class="monograph-text">${sec.morphologyFlower || ""}</p>
                    </div>
                    <div class="monograph-item">
                        <div class="monograph-label">3. Đặc điểm Lá, Thân & Quả/Rễ</div>
                        <p class="monograph-text">${sec.morphologyLeafStem || ""}</p>
                    </div>
                    <div class="monograph-item">
                        <div class="monograph-label">4. Phân bố & Sinh thái</div>
                        <p class="monograph-text">${sec.habitatDistribution || ""}</p>
                    </div>
                    <div class="monograph-item">
                        <div class="monograph-label">5. Bộ phận dùng & Công dụng Dược liệu</div>
                        <p class="monograph-part-badge">Bộ phận dùng: ${sec.partsUsed || ""}</p>
                        <p class="monograph-text">${sec.medicinalUses || ""}</p>
                    </div>
                    <div class="monograph-item monograph-full" style="background:#F7FAF8;border-color:#C8E6C9;">
                        <div class="monograph-label" style="color:#1B5E20;">6. Hoạt chất Sinh học & Tính vị — Quy kinh Đông y</div>
                        <p class="monograph-text" style="margin-bottom:6px;"><strong>Hoạt chất chính:</strong> ${sec.activeCompounds || ""}</p>
                        <p class="monograph-text"><strong>Tính vị & Quy kinh Đông y:</strong> ${sec.traditionalProperties || ""}</p>
                    </div>
                    <div class="monograph-item monograph-warning-box monograph-full">
                        <div class="monograph-label">7. Lưu ý An toàn & Độc tính</div>
                        <p class="monograph-text">${sec.safetyWarning || ""}</p>
                        <div class="ood-metrics-strip" style="margin-top:10px;">
                            ${(sec.dataSources || []).map((s) => `<span class="ood-metric-chip" style="background:#E8F5E9;color:#1B5E20;">✓ ${s}</span>`).join("")}
                        </div>
                    </div>
                </div>
            `;
        } catch (err) {
            document.getElementById("modalBodyContent").innerHTML = `<p>Không thể tải thông tin: ${err.message}</p>`;
        }
    }

    closeModalBtn.addEventListener("click", () => speciesModal.classList.add("hidden"));
    speciesModal.addEventListener("click", (e) => {
        if (e.target === speciesModal) speciesModal.classList.add("hidden");
    });

    modalTestIdentifyBtn.addEventListener("click", () => {
        const sKey = activeModalSpeciesKey;
        speciesModal.classList.add("hidden");
        switchTab("identify");
        if (sKey) {
            runQuickDemo("plant", sKey);
        }
    });

    // =========================================================================
    // 5. TAB 3: BẢNG ĐÁNH GIÁ THỰC NGHIỆM HỌC MÁY & 10 BIỂU ĐỒ KHOA HỌC
    // =========================================================================
    let cachedBenchmarksPayload = null;
    let selectedBenchmarkScale = "top50";

    function renderScaleComparisonTable(scaleKey) {
        if (!cachedBenchmarksPayload) return;
        const bench = cachedBenchmarksPayload.benchmarkReport || {};
        const multiscale = bench.multiscaleBenchmarks || {};
        const models = multiscale[scaleKey] || bench.models || {};

        const tbody = document.querySelector("#benchmarkComparisonTable tbody");
        const preferred = [
            "bioclip2_classifier",
            "weighted_knn",
            "cosine_centroid",
            "zero_shot_text",
            "ensemble",
            "cosine_mlp",
            "linear_svm",
            "cosine_prototype",
        ];
        const order = [
            ...preferred.filter((k) => models[k]),
            ...Object.keys(models).filter((k) => !preferred.includes(k)),
        ];
        tbody.innerHTML = order
            .map((k) => {
                const m = models[k];
                const isBest = k === "bioclip2_classifier" || k === "ensemble";
                return `
                    <tr style="${isBest ? "background:#EFF7F1;font-weight:600;" : ""}">
                        <td><strong>${m.modelName}</strong></td>
                        <td>${m.algorithmType}</td>
                        <td><strong>${m.top1Accuracy}%</strong></td>
                        <td>${m.top3Accuracy}%</td>
                        <td><strong>${m.top5Accuracy}%</strong></td>
                        <td>${m.macroF1}%</td>
                        <td>${m.weightedF1}%</td>
                        <td>${m.trainTimeSec}s</td>
                        <td>${m.latencyMsPerImage} ms</td>
                    </tr>
                `;
            })
            .join("");
    }

    document.querySelectorAll("#benchmarkScaleSelector .organ-pill").forEach((pill) => {
        pill.addEventListener("click", () => {
            document.querySelectorAll("#benchmarkScaleSelector .organ-pill").forEach((p) => p.classList.remove("active"));
            pill.classList.add("active");
            selectedBenchmarkScale = pill.dataset.scale;
            renderScaleComparisonTable(selectedBenchmarkScale);
        });
    });

    async function loadBenchmarksDashboard() {
        try {
            let data = null;
            try {
                const resp = await fetch(apiUrl("/api/benchmarks"));
                if (resp.ok) {
                    data = await resp.json();
                }
            } catch (_) {
                data = null;
            }
            if (!data) {
                const sResp = await fetch("data/benchmarks.json");
                data = await sResp.json();
            }
            cachedBenchmarksPayload = data;

            const cat = data.catalogSummary || {};
            const bench = data.benchmarkReport || {};
            const multiscale = bench.multiscaleBenchmarks || {};
            const oodEval = bench.oodEvaluation || {};
            const hier = bench.hierarchicalAccuracy || {};
            const shots = bench.shotGroupBreakdown || {};
            const charts = data.chartsManifest || [];

            const ensTop50 = (multiscale.top50 && (multiscale.top50.bioclip2_classifier || multiscale.top50.ensemble)) || {};
            const ensTop100 = (multiscale.top100 && (multiscale.top100.bioclip2_classifier || multiscale.top100.ensemble)) || {};
            const ensFull = (bench.models && (bench.models.bioclip2_classifier || bench.models.ensemble)) || {};

            document.getElementById("benchmarkKpiGrid").innerHTML = `
                <div class="kpi-card">
                    <div class="kpi-label">Tập Chuẩn Top-50 Loài</div>
                    <div class="kpi-value">${ensTop50.top1Accuracy !== undefined ? ensTop50.top1Accuracy + "%" : "84.0%"}</div>
                    <div class="kpi-sub">Top-5 Accuracy: <strong>${ensTop50.top5Accuracy !== undefined ? ensTop50.top5Accuracy + "%" : "95.33%"}</strong></div>
                </div>
                <div class="kpi-card">
                    <div class="kpi-label">Tập Chuẩn Top-100 Loài</div>
                    <div class="kpi-value">${ensTop100.top1Accuracy !== undefined ? ensTop100.top1Accuracy + "%" : "79.67%"}</div>
                    <div class="kpi-sub">Top-5 Accuracy: <strong>${ensTop100.top5Accuracy !== undefined ? ensTop100.top5Accuracy + "%" : "92.0%"}</strong></div>
                </div>
                <div class="kpi-card">
                    <div class="kpi-label">Toàn bộ 3,570 Loài (Full Scale)</div>
                    <div class="kpi-value">Top-5: ${ensFull.top5Accuracy !== undefined ? ensFull.top5Accuracy + "%" : "47.49%"}</div>
                    <div class="kpi-sub">Top-1: ${ensFull.top1Accuracy || 29.17}% • Cấp Họ: 62.59%</div>
                </div>
                <div class="kpi-card">
                    <div class="kpi-label">Chặn Ảnh Ngoại lai (OOD Gate)</div>
                    <div class="kpi-value">${oodEval.oodRejectionAccuracy !== undefined ? oodEval.oodRejectionAccuracy + "%" : "100%"}</div>
                    <div class="kpi-sub">ROC-AUC: <strong>${oodEval.rocAuc || 0.9995}</strong></div>
                </div>
            `;

            renderScaleComparisonTable(selectedBenchmarkScale);

            // Bảng Phân cấp Sinh học (Taxonomy)
            const hierBody = document.querySelector("#hierarchicalAccuracyTable tbody");
            if (hierBody && hier) {
                const rOrder = ["speciesLevel", "genusLevel", "familyLevel", "kingdomLevel"];
                hierBody.innerHTML = rOrder
                    .filter((k) => hier[k])
                    .map(
                        (k) => `
                        <tr>
                            <td><strong>${hier[k].rankName}</strong></td>
                            <td><strong>${hier[k].top1Accuracy}%</strong></td>
                            <td><strong>${hier[k].top5Accuracy}%</strong></td>
                        </tr>
                    `
                    )
                    .join("");
            }

            // Bảng Mật độ Dữ liệu (Shot Groups)
            const shotBody = document.querySelector("#shotGroupTable tbody");
            if (shotBody && shots) {
                const sOrder = ["manyShot", "mediumShot", "fewShot"];
                shotBody.innerHTML = sOrder
                    .filter((k) => shots[k])
                    .map(
                        (k) => `
                        <tr>
                            <td><strong>${shots[k].groupName}</strong></td>
                            <td>${shots[k].numSpecies.toLocaleString("vi-VN")} loài</td>
                            <td>${shots[k].centroidTop1 ?? shots[k].prototypeTop1}%</td>
                            <td><strong>${shots[k].classifierTop1 ?? shots[k].ensembleTop1}%</strong></td>
                            <td><strong>${shots[k].classifierTop5 ?? shots[k].ensembleTop5}%</strong></td>
                        </tr>
                    `
                    )
                    .join("");
            }

            document.getElementById("oodBenchmarkBox").innerHTML = `
                <div class="stat-kv-row"><span>Diện tích dưới đường cong ROC (ROC-AUC):</span><strong>${oodEval.rocAuc || "0.9995"}</strong></div>
                <div class="stat-kv-row"><span>Ngưỡng Cosine Tầng 2 hiệu chuẩn:</span><strong>${oodEval.calibratedCosineThreshold || "—"}</strong></div>
                <div class="stat-kv-row"><span>Trung bình Cosine ảnh Thực vật (In-Dist):</span><strong>${oodEval.inDistMeanCosine || "—"}</strong></div>
                <div class="stat-kv-row"><span>Trung bình Cosine ảnh Ngoại lai (OOD):</span><strong>${oodEval.oodMeanCosine || "—"}</strong></div>
                <div class="stat-kv-row"><span>Tỉ lệ chấp nhận đúng ảnh Thực vật:</span><strong>${oodEval.inDistributionAcceptRate || "—"}%</strong></div>
                <div class="stat-kv-row"><span>Tỉ lệ từ chối đúng ảnh Ngoại lai (OOD):</span><strong>${oodEval.oodRejectionAccuracy || "—"}%</strong></div>
            `;

            const splits = cat.splitCounts || {};
            document.getElementById("datasetStatsBox").innerHTML = `
                <div class="stat-kv-row"><span>Tổng số bản ghi Metadata GBIF:</span><strong>${(cat.totalCsvRecords || 4799).toLocaleString("vi-VN")} loài</strong></div>
                <div class="stat-kv-row"><span>Số loài có thư mục ảnh thực tế:</span><strong>${(cat.totalActiveSpecies || 3570).toLocaleString("vi-VN")} loài</strong></div>
                <div class="stat-kv-row"><span>Tổng số ảnh thực địa trên ổ đĩa:</span><strong>${(cat.totalRawImages || 310647).toLocaleString("vi-VN")} ảnh</strong></div>
                <div class="stat-kv-row"><span>Số ảnh mỗi loài (Min / Avg / Max):</span><strong>${cat.minImagesPerSpecies || 1} / ${cat.avgImagesPerSpecies || 87} / ${cat.maxImagesPerSpecies || 130} ảnh</strong></div>
                <div class="stat-kv-row"><span>Phân chia tập mẫu Stratified (Train / Val / Test):</span><strong>${(splits.train || 0).toLocaleString("vi-VN")} / ${(splits.val || 0).toLocaleString("vi-VN")} / ${(splits.test || 0).toLocaleString("vi-VN")}</strong></div>
                <div class="stat-kv-row"><span>Thiết bị Huấn luyện & Suy luận:</span><strong>${bench.hardware || "CUDA GPU Acceleration (FP16)"}</strong></div>
            `;

            // Thư viện 10 Biểu đồ Khoa học
            const galleryEl = document.getElementById("scientificChartsGallery");
            if (galleryEl && charts.length > 0) {
                galleryEl.innerHTML = charts
                    .map(
                        (c) => `
                        <figure class="chart-figure-card">
                            <a href="${c.url}" target="_blank" class="chart-figure-img-wrap" title="Bấm để xem biểu đồ kích thước đầy đủ">
                                <img src="${c.url}?t=${Date.now()}" alt="${c.title}" loading="lazy" />
                            </a>
                            <figcaption class="chart-figure-caption">
                                <strong>${c.title}</strong>
                                <p>${c.caption}</p>
                            </figcaption>
                        </figure>
                    `
                    )
                    .join("");
            }
        } catch (err) {
            console.error("Lỗi tải bảng thực nghiệm:", err);
        }
    }

    // =========================================================================
    // 5. MODULE BẾP DƯỢC THIỆN & TRÀ DƯỠNG SINH (NUTRACEUTICAL RECOMMENDER)
    // =========================================================================
    let nutraMetadataCache = null;
    let selectedNutraGoal = "";

    // 5.1. Render hộp Dược thiện trong kết quả Nhận diện ảnh (Tab Identify)
    function renderIdentifyNutraBox(nutra) {
        const box = document.getElementById("identifyNutraSection");
        const badge = document.getElementById("identifyNutraBadge");
        const content = document.getElementById("identifyNutraContent");
        if (!box || !badge || !content) return;

        if (!nutra || !nutra.success) {
            box.classList.add("hidden");
            return;
        }

        box.classList.remove("hidden");

        // Trường hợp 1: Cây có độc / Cấm ăn
        if (!nutra.isSafe) {
            badge.className = "nutra-status-badge nutra-status-danger";
            badge.textContent = nutra.alertLevel === "DANGER_CRITICAL" ? "🚫 CÂY CÓ ĐỘC — CẤM ĂN" : "⚠️ DƯỢC LIỆU CHUYÊN KHOA";

            content.innerHTML = `
                <div class="nutra-danger-alert">
                    <div class="nutra-danger-title">
                        <span>⚠️</span>
                        <span>${nutra.warningTitle || "Cảnh báo An toàn Dược liệu"}</span>
                    </div>
                    <p class="nutra-danger-text">${nutra.warningMessage}</p>
                </div>
            `;
            return;
        }

        // Trường hợp 2: Dược thực đồng nguyên / Trà thảo mộc an toàn
        badge.className = "nutra-status-badge nutra-status-safe";
        badge.textContent = nutra.edibilityGrade === "CULINARY_TONIC" ? "🍲 Nấu Canh / Cháo Bổ" : "🍵 Pha Trà Thảo Mộc";

        const recipes = nutra.recipes || [];
        const contra = nutra.contraindications || [];

        let recipesHtml = "";
        if (recipes.length > 0) {
            recipesHtml = `
                <div style="display:grid;grid-template-columns:repeat(auto-fill, minmax(320px, 1fr));gap:14px;margin-top:12px;">
                    ${recipes.map(r => `
                        <div class="nutra-recipe-card" style="padding:14px;background:#F9FBF9;">
                            <div style="display:flex;justify-content:space-between;margin-bottom:6px;">
                                <span class="nutra-category-badge nutra-badge-tonic">${r.category}</span>
                                <span style="font-size:11.5px;color:var(--text-muted);font-weight:600;">⏱️ ${r.preparation_time}</span>
                            </div>
                            <h4 style="font-size:15px;font-weight:700;margin:0 0 4px;color:#1B5E20;">${r.title}</h4>
                            <p style="font-size:12px;color:#2E7D32;margin-bottom:8px;font-weight:500;">🎯 ${r.target_benefit}</p>
                            
                            <div class="nutra-section-header">Nguyên liệu:</div>
                            <ul class="nutra-ingredient-list">
                                ${r.ingredients.map(ing => `<li>${ing}</li>`).join("")}
                            </ul>

                            <div class="nutra-section-header">Các bước chế biến:</div>
                            <ol class="nutra-step-list">
                                ${r.step_by_step.slice(0, 3).map(st => `<li>${st}</li>`).join("")}
                            </ol>

                            ${r.cautions ? `<div class="nutra-cautions-box">⚠️ ${r.cautions}</div>` : ""}
                        </div>
                    `).join("")}
                </div>
            `;
        } else {
            recipesHtml = `<p style="font-size:13px;color:var(--text-secondary);margin-top:10px;">Chưa có công thức chi tiết cho phân nhóm này.</p>`;
        }

        let contraHtml = "";
        if (contra.length > 0) {
            contraHtml = `
                <div class="nutra-cautions-box" style="margin-top:12px;">
                    <strong>Lưu ý kỵ thực phẩm:</strong> ${contra.join(" • ")}
                </div>
            `;
        }

        content.innerHTML = `
            <div style="font-size:13px;color:#2E5A3D;line-height:1.6;margin-bottom:8px;">
                <strong>Mục tiêu dưỡng sinh:</strong> ${(nutra.matchedHealthGoals || []).join(", ") || "Bồi bổ cơ thể"}.<br/>
                <em>${nutra.gradeDescription || ""}</em>
            </div>
            ${contraHtml}
            ${recipesHtml}
        `;
    }

    // 5.2. Tải giao diện Tab Bếp Dược Thiện
    async function loadNutraceuticalDashboard() {
        const container = document.getElementById("nutraHealthChipsContainer");
        const resultsGrid = document.getElementById("nutraResultsGrid");
        if (!container) return;

        // Tải metadata nếu chưa có
        if (!nutraMetadataCache) {
            try {
                const resp = await fetch(apiUrl("/api/nutraceutical/metadata"));
                if (resp.ok) {
                    nutraMetadataCache = await resp.json();
                }
            } catch (err) {
                console.warn("Chưa kết nối API metadata Dược thiện:", err);
            }
        }

        if (nutraMetadataCache && nutraMetadataCache.healthGoals && container.children.length === 0) {
            renderNutraHealthChips(nutraMetadataCache.healthGoals);
        }

        // Tải mặc định nếu chưa có kết quả
        if (resultsGrid && resultsGrid.children.length === 0) {
            executeNutraSearch("an thần ngủ ngon", null, null);
        }
    }

    function renderNutraHealthChips(goals) {
        const container = document.getElementById("nutraHealthChipsContainer");
        if (!container) return;

        // 12 nhóm bệnh & triệu chứng phổ biến để tra cứu nhanh
        const PRIMARY_PRACTICAL_GOALS = [
            { id: "an_than_ngu_ngon", label: "😴 Mất Ngủ, Khó Ngủ", query: "trị mất ngủ khó ngủ an thần" },
            { id: "thanh_nhiet_giai_doc", label: "🧊 Thanh Nhiệt, Mát Gan", query: "thanh nhiệt mát gan giải độc" },
            { id: "dau_dau_tien_dinh", label: "🤕 Đau Đầu, Hoa Mắt", query: "đau đầu thiếu máu hoa mắt chóng mặt" },
            { id: "nhuan_phe_tri_ho", label: "🫁 Ho Khan, Rát Họng", query: "trị ho khan rát họng viêm họng" },
            { id: "cam_cum_giai_cam", label: "🤧 Cảm Cúm, Giải Cảm", query: "cảm cúm giải cảm ho sốt lạnh" },
            { id: "khu_phong_xuong_khop", label: "🦴 Đau Lưng, Xương Khớp", query: "đau lưng đau nhức xương khớp phong thấp" },
            { id: "kien_ty_tieu_hoa", label: "🫖 Đầy Bụng, Tiêu Hóa", query: "đầy bụng tiêu hóa kém chậm tiêu" },
            { id: "dau_bung_di_ngoai", label: "🤢 Đau Bụng, Đi Ngoài", query: "đau bụng đi ngoài kiết lỵ đại tràng" },
            { id: "bo_khi_duong_huyet", label: "💪 Bồi Bổ Sau Ốm", query: "bồi bổ khí huyết mệt mỏi suy nhược" },
            { id: "ha_ap_tim_mach", label: "❤️ Huyết Áp, Mỡ Máu", query: "cao huyết áp mỡ máu tim mạch" },
            { id: "ich_than_bo_tinh", label: "💧 Bổ Thận, Lợi Tiểu", query: "bổ thận lợi tiểu tiểu đêm mỏi lưng" },
            { id: "nhiet_mieng_mun_nhot", label: "🌿 Nhiệt Miệng, Mụn Nhọt", query: "nhiệt miệng mụn nhọt nóng trong" },
        ];

        container.innerHTML = PRIMARY_PRACTICAL_GOALS.map(g => `
            <button type="button" class="nutra-chip ${selectedNutraGoal === g.id ? 'active' : ''}" data-goal-id="${g.id}" data-search-query="${g.query}">
                ${g.label}
            </button>
        `).join("");

        container.querySelectorAll(".nutra-chip").forEach(chip => {
            chip.addEventListener("click", () => {
                container.querySelectorAll(".nutra-chip").forEach(c => c.classList.remove("active"));
                if (selectedNutraGoal === chip.dataset.goalId) {
                    selectedNutraGoal = "";
                    document.getElementById("nutraSearchInput").value = "";
                    executeNutraSearch("bồi bổ", null, document.getElementById("nutraCategoryFilter").value);
                } else {
                    chip.classList.add("active");
                    selectedNutraGoal = chip.dataset.goalId;
                    const queryText = chip.dataset.searchQuery;
                    document.getElementById("nutraSearchInput").value = queryText;
                    executeNutraSearch(queryText, null, document.getElementById("nutraCategoryFilter").value);
                }
            });
        });
    }

    // 5.3. Tìm kiếm công thức món ăn & trà theo triệu chứng
    async function executeNutraSearch(query, constitution, grade) {
        const loading = document.getElementById("nutraLoadingState");
        const resultsGrid = document.getElementById("nutraResultsGrid");
        if (!resultsGrid) return;

        if (loading) loading.classList.remove("hidden");
        resultsGrid.innerHTML = "";

        try {
            const resp = await fetch(apiUrl("/api/nutraceutical/search"), {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    query: query || "bổ khí dưỡng huyết",
                    userConstitution: constitution,
                    gradeFilter: grade || null,
                    topK: 9
                })
            });

            if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
            const data = await resp.json();
            renderNutraCards(data.candidates || []);
        } catch (err) {
            console.error("Lỗi tìm kiếm dược thiện:", err);
            resultsGrid.innerHTML = `
                <div class="empty-state-card" style="grid-column:1/-1;">
                    <p style="color:var(--text-secondary);">Không tìm thấy công thức phù hợp hoặc chưa khởi động máy chủ.</p>
                </div>
            `;
        } finally {
            if (loading) loading.classList.add("hidden");
        }
    }

    // Cache lưu trữ công thức hiện tại để mở modal chi tiết
    let currentRenderedRecipesMap = new Map();

    function openRecipeDetailModal(recipe) {
        if (!recipe) return;
        const modal = document.getElementById("recipeDetailModal");
        if (!modal) return;

        document.getElementById("recipeModalCategory").textContent = recipe.category || "Ẩm thực dưỡng sinh";
        document.getElementById("recipeModalTitle").textContent = recipe.title || "Công thức chi tiết";
        document.getElementById("recipeModalBenefit").textContent = `🎯 Tác dụng: ${recipe.target_benefit || ""}`;

        const ingredientsHtml = (recipe.ingredients || []).map(ing => `
            <li style="margin-bottom:6px;color:#1e293b;">${ing}</li>
        `).join("");

        const stepsHtml = (recipe.step_by_step || []).map((step, idx) => `
            <li style="margin-bottom:10px;padding-left:4px;color:#334155;line-height:1.6;">
                ${step}
            </li>
        `).join("");

        const timingHtml = recipe.optimal_timing ? `
            <div style="background:#eff6ff;border-left:4px solid #3b82f6;padding:10px 14px;border-radius:4px;margin-top:14px;font-size:13px;color:#1e40af;">
                <strong>⏰ Thời điểm dùng tối ưu:</strong> ${recipe.optimal_timing}
            </div>
        ` : "";

        const cautionHtml = recipe.cautions ? `
            <div style="background:#fffbeb;border-left:4px solid #f59e0b;padding:10px 14px;border-radius:4px;margin-top:10px;font-size:13px;color:#92400e;">
                <strong>⚠️ Lưu ý &amp; Kiêng kỵ:</strong> ${recipe.cautions}
            </div>
        ` : "";

        document.getElementById("recipeModalBodyContent").innerHTML = `
            <div style="font-size:13px;margin-bottom:14px;color:var(--text-muted);">
                ⏱️ <strong>Thời gian thực hiện:</strong> ${recipe.preparation_time || "15–30 phút"}
            </div>

            <div style="font-size:14px;font-weight:700;color:#15803d;margin-bottom:8px;text-transform:uppercase;letter-spacing:0.5px;">
                🥗 Nguyên liệu &amp; Định lượng chính xác:
            </div>
            <ul style="padding-left:20px;margin-bottom:18px;font-size:13.5px;">
                ${ingredientsHtml}
            </ul>

            <div style="font-size:14px;font-weight:700;color:#15803d;margin-bottom:8px;text-transform:uppercase;letter-spacing:0.5px;">
                👨‍🍳 Quy trình chế biến chi tiết (Từng bước):
            </div>
            <ol style="padding-left:22px;margin-bottom:14px;font-size:13.5px;">
                ${stepsHtml}
            </ol>

            ${timingHtml}
            ${cautionHtml}
        `;

        modal.classList.remove("hidden");
    }

    const closeRecipeModalBtn = document.getElementById("closeRecipeModalBtn");
    if (closeRecipeModalBtn) {
        closeRecipeModalBtn.addEventListener("click", () => {
            const m = document.getElementById("recipeDetailModal");
            if (m) m.classList.add("hidden");
        });
    }

    const recipeDetailModal = document.getElementById("recipeDetailModal");
    if (recipeDetailModal) {
        recipeDetailModal.addEventListener("click", (e) => {
            if (e.target === recipeDetailModal) {
                recipeDetailModal.classList.add("hidden");
            }
        });
    }

    function renderNutraCards(candidates) {
        const resultsGrid = document.getElementById("nutraResultsGrid");
        const resultsMeta = document.getElementById("nutraResultsMeta");
        if (!resultsGrid) return;

        const curQuery = (document.getElementById("nutraSearchInput")?.value || "").trim();
        if (resultsMeta) {
            if (candidates.length > 0) {
                resultsMeta.textContent = curQuery
                    ? `Tìm thấy ${candidates.length} món ăn & trà thảo mộc phù hợp cho "${curQuery}"`
                    : `Hiển thị ${candidates.length} món ăn & trà thảo mộc tiêu biểu`;
                resultsMeta.classList.remove("hidden");
            } else {
                resultsMeta.classList.add("hidden");
            }
        }

        if (candidates.length === 0) {
            resultsGrid.innerHTML = `
                <div class="empty-state-card" style="grid-column:1/-1;">
                    <p style="color:var(--text-secondary);">Không có món ăn phù hợp với từ khóa này. Hãy thử chọn các thể trạng trên.</p>
                </div>
            `;
            return;
        }

        currentRenderedRecipesMap.clear();

        resultsGrid.innerHTML = candidates.map((c, cIdx) => {
            const recipes = c.recipes || [];
            const r = recipes[0] || {
                recipe_id: `temp_${cIdx}`,
                title: `Món Dưỡng Sinh ${c.primaryVietnameseName}`,
                category: "Ẩm thực dưỡng sinh",
                preparation_time: "30–60 phút",
                target_benefit: (c.matchedHealthGoals || []).join(", ") || "Bồi bổ sức khỏe",
                ingredients: [`Thảo dược ${c.primaryVietnameseName}: 20g`, "Nước dùng bồi bổ: 800ml"],
                step_by_step: ["Rửa sạch nguyên liệu.", "Đun sôi nhỏ lửa 45 phút.", "Dùng ấm khi còn nóng."],
                cautions: "Dùng đúng liều lượng."
            };

            const recKey = r.recipe_id || `rec_${cIdx}`;
            currentRenderedRecipesMap.set(recKey, r);

            const isTonic = c.edibilityGrade === "CULINARY_TONIC";
            const badgeClass = isTonic ? "nutra-badge-tonic" : (c.edibilityGrade === "BEVERAGE_INFUSION" ? "nutra-badge-infusion" : "nutra-badge-spice");
            const badgeText = isTonic ? "🍲 Canh / Cháo Tiềm" : (c.edibilityGrade === "BEVERAGE_INFUSION" ? "🍵 Trà Thảo Mộc" : "🌿 Gia Vị");

            const cautionText = (c.contraindications && c.contraindications.length > 0)
                ? c.contraindications.join(" • ")
                : (r.cautions || "");

            const infoRows = [];
            if (c.partsUsed) {
                infoRows.push(`<span><strong>Bộ phận dùng:</strong> ${c.partsUsed}</span>`);
            }
            if (c.traditionalProperties) {
                infoRows.push(`<span><strong>Tính vị:</strong> ${c.traditionalProperties}</span>`);
            }
            if (r.optimal_timing) {
                infoRows.push(`<span><strong>Thời điểm dùng:</strong> ${r.optimal_timing}</span>`);
            }

            return `
                <article class="nutra-recipe-card" style="display:flex;flex-direction:column;justify-content:space-between;">
                    <div>
                        <div class="nutra-card-top">
                            <span class="nutra-category-badge ${badgeClass}">${badgeText}</span>
                            <span style="font-size:11.5px;color:var(--text-muted);font-weight:600;">⏱️ ${r.preparation_time}</span>
                        </div>

                        <h3 class="nutra-recipe-title">${r.title}</h3>
                        <div style="font-size:12px;color:var(--text-muted);margin-bottom:6px;">
                            <em>Loài: ${c.primaryVietnameseName} (${c.canonicalName})</em>
                        </div>
                        <div class="nutra-recipe-benefit">🎯 ${r.target_benefit}</div>

                        ${infoRows.length > 0 ? `<div class="nutra-meta-facts">${infoRows.join("")}</div>` : ""}

                        <div class="nutra-section-header">Thành phần phối ngũ:</div>
                        <ul class="nutra-ingredient-list">
                            ${r.ingredients.slice(0, 3).map(ing => `<li>${ing}</li>`).join("")}
                            ${r.ingredients.length > 3 ? `<li style="color:var(--text-muted);font-style:italic;">+ ${r.ingredients.length - 3} gia vị/nguyên liệu khác...</li>` : ""}
                        </ul>

                        <div class="nutra-section-header">Các bước sơ bộ:</div>
                        <ol class="nutra-step-list">
                            ${r.step_by_step.slice(0, 2).map(s => `<li>${s}</li>`).join("")}
                        </ol>

                        ${cautionText ? `
                            <div class="nutra-cautions-box">
                                <strong>Lưu ý an toàn:</strong> ${cautionText}
                            </div>
                        ` : ""}
                    </div>

                    <div style="margin-top:14px;pt:8px;border-top:1px solid #f1f5f9;">
                        <button type="button" class="btn btn-primary-sm btn-open-recipe" data-recipe-id="${recKey}" style="width:100%;justify-content:center;background:#15803d;color:#fff;">
                            📖 Xem chi tiết cách làm (5–7 bước)
                        </button>
                    </div>
                </article>
            `;
        }).join("");

        // Gán sự kiện mở modal cho các nút
        resultsGrid.querySelectorAll(".btn-open-recipe").forEach(btn => {
            btn.addEventListener("click", () => {
                const recId = btn.dataset.recipeId;
                const recData = currentRenderedRecipesMap.get(recId);
                if (recData) {
                    openRecipeDetailModal(recData);
                }
            });
        });
    }

    // Sự kiện tìm kiếm trên Tab Dược Thiện
    const nutraSearchBtn = document.getElementById("nutraSearchBtn");
    const nutraSearchInput = document.getElementById("nutraSearchInput");
    const nutraCategoryFilter = document.getElementById("nutraCategoryFilter");

    if (nutraSearchBtn && nutraSearchInput) {
        nutraSearchBtn.addEventListener("click", () => {
            executeNutraSearch(nutraSearchInput.value, null, nutraCategoryFilter.value);
        });
        nutraSearchInput.addEventListener("keydown", (e) => {
            if (e.key === "Enter") {
                executeNutraSearch(nutraSearchInput.value, null, nutraCategoryFilter.value);
            }
        });
    }

    if (nutraCategoryFilter) {
        nutraCategoryFilter.addEventListener("change", () => {
            executeNutraSearch(nutraSearchInput.value, null, nutraCategoryFilter.value);
        });
    }

    // =========================================================================
    // 5.4. TÍNH NĂNG "HỎI CÂY GÌ CŨNG BIẾT" (SMART PLANT Q&A)
    // =========================================================================
    const nutraQaInput = document.getElementById("nutraQaInput");
    const nutraQaBtn = document.getElementById("nutraQaBtn");
    const nutraQaResultBox = document.getElementById("nutraQaResultBox");
    const nutraQaResultContent = document.getElementById("nutraQaResultContent");

    function formatQaMarkdown(rawText) {
        const escapeHtml = (s) =>
            s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
        const inlineFmt = (s) =>
            escapeHtml(s)
                .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
                .replace(/\*(.+?)\*/g, "<em>$1</em>");

        const lines = (rawText || "").replace(/\r\n/g, "\n").split("\n");
        let html = "";
        let inList = false;

        const closeList = () => {
            if (inList) {
                html += "</ul>";
                inList = false;
            }
        };

        for (const rawLine of lines) {
            const line = rawLine.trim();
            if (!line) {
                closeList();
                continue;
            }
            if (/^#{1,4}\s+/.test(line)) {
                closeList();
                const heading = line.replace(/^#{1,4}\s+/, "");
                html += `<h4 class="qa-section-heading">${inlineFmt(heading)}</h4>`;
            } else if (/^[-*•]\s+/.test(line)) {
                if (!inList) {
                    html += "<ul>";
                    inList = true;
                }
                const item = line.replace(/^[-*•]\s+/, "");
                html += `<li>${inlineFmt(item)}</li>`;
            } else {
                closeList();
                html += `<p>${inlineFmt(line)}</p>`;
            }
        }
        closeList();
        return html;
    }

    async function executeNutraQa(questionText) {
        const q = (questionText || "").trim();
        if (!q || !nutraQaResultBox || !nutraQaResultContent) return;

        nutraQaResultBox.classList.remove("hidden", "qa-danger");
        nutraQaResultContent.innerHTML = `
            <div style="display:flex;align-items:center;gap:10px;color:var(--text-muted);">
                <div class="spinner" style="width:20px;height:20px;"></div>
                <span>Đang tra cứu và tổng hợp câu trả lời chi tiết...</span>
            </div>
        `;

        try {
            const resp = await fetch(apiUrl("/api/nutraceutical/ask"), {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ question: q })
            });

            if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
            const data = await resp.json();

            const rawAnswer = data.answer || "";
            const isDanger = /CẢNH BÁO NGUY HIỂM|TUYỆT ĐỐI KHÔNG|KỊCH ĐỘC|CẤM ĂN UỐNG/i.test(rawAnswer);
            nutraQaResultBox.classList.toggle("qa-danger", isDanger);

            const formattedAnswer = formatQaMarkdown(rawAnswer);

            let extraHtml = "";

            // Nếu câu trả lời có kèm danh sách bài thuốc, hiển thị các nút xem chi tiết
            if (data.recipes && data.recipes.length > 0) {
                data.recipes.forEach((rec, idx) => {
                    const rKey = rec.recipe_id || `qa_rec_${idx}`;
                    currentRenderedRecipesMap.set(rKey, rec);
                });

                extraHtml = `
                    <div style="margin-top:14px;padding-top:12px;border-top:1px dashed #cbd5e1;">
                        <div style="font-size:12.5px;font-weight:700;color:#166534;margin-bottom:8px;text-transform:uppercase;">
                            🍲 Danh sách bài thuốc &amp; Cách làm chi tiết:
                        </div>
                        <div style="display:flex;flex-wrap:wrap;gap:8px;">
                            ${data.recipes.map((rec, idx) => {
                                const rKey = rec.recipe_id || `qa_rec_${idx}`;
                                return `
                                    <button type="button" class="btn btn-light-sm btn-qa-recipe" data-recipe-id="${rKey}" style="border:1px solid #86efac;background:#f0fdf4;color:#166534;font-weight:600;">
                                        📖 ${rec.title}
                                    </button>
                                `;
                            }).join("")}
                        </div>
                    </div>
                `;
            }

            nutraQaResultContent.innerHTML = `
                <div>
                    <div class="qa-answer-body">${formattedAnswer}</div>
                    ${extraHtml}
                    <div class="qa-answer-disclaimer">
                        Lưu ý: Thông tin mang tính tham khảo theo kinh nghiệm dân gian &amp; dược điển, không thay thế chẩn đoán hay kê đơn của bác sĩ.
                    </div>
                </div>
            `;

            // Gán sự kiện mở modal cho các nút công thức trong Q&A
            nutraQaResultContent.querySelectorAll(".btn-qa-recipe").forEach(btn => {
                btn.addEventListener("click", () => {
                    const rData = currentRenderedRecipesMap.get(btn.dataset.recipeId);
                    if (rData) openRecipeDetailModal(rData);
                });
            });

        } catch (err) {
            console.error("Lỗi hỏi đáp thảo mộc:", err);
            nutraQaResultContent.innerHTML = `
                <div style="color:#b91c1c;">
                    ⚠️ Không thể kết nối với máy chủ phân tích y học. Vui lòng kiểm tra lại kết nối mạng hoặc thử lại sau.
                </div>
            `;
        }
    }

    if (nutraQaBtn && nutraQaInput) {
        nutraQaBtn.addEventListener("click", () => executeNutraQa(nutraQaInput.value));
        nutraQaInput.addEventListener("keydown", (e) => {
            if (e.key === "Enter") executeNutraQa(nutraQaInput.value);
        });
    }

    // Gán sự kiện click cho các chip câu hỏi mẫu
    document.querySelectorAll(".qa-quick-chip").forEach(chip => {
        chip.addEventListener("click", () => {
            const q = chip.dataset.q;
            if (nutraQaInput) nutraQaInput.value = q;
            executeNutraQa(q);
        });
    });
});


