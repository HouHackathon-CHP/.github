<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->

<div align="center">

# HouHackathon-CHP

**DX-OS Core · OpenCity · ProcureFlow**

Nền tảng lõi chuyển đổi số nguồn mở, ứng dụng đô thị và nghiệp vụ mua sắm độc lập.

[Core](https://github.com/HouHackathon-CHP/dxos-core) · [OpenCity](https://opencity.id.vn/) · [ProcureFlow](https://github.com/HouHackathon-CHP/dxos-core/tree/main/examples/procureflow) · [Tài liệu](https://houhackathon-chp.github.io/opencity-documents/) · [Apache-2.0](https://github.com/HouHackathon-CHP/.github/blob/main/LICENSE)

**Tiếng Việt** | [English](https://github.com/HouHackathon-CHP/.github/blob/main/profile/README_EN.md)

</div>

---

Chúng tôi xây dựng **DX-OS Core** cho [OLP 2026](https://vfossa.vn/tin-tuc/de-thi-phan-mem-nguon-mo-olp-2026-798.html): nền tảng headless cung cấp định danh, API, dữ liệu, tệp, workflow và năng lực dùng chung. **OpenCity** sử dụng Core cho dịch vụ đô thị; **ProcureFlow** minh họa một nghiệp vụ khác được cài bằng gói khai báo, chạy với Core độc lập.

## Kiến trúc hiện tại

Đối chiếu mã trên nhánh `main` của các repo ngày **09/12/2026**.

[![Sơ đồ động kiến trúc DX-OS Core, OpenCity và ProcureFlow](https://raw.githubusercontent.com/HouHackathon-CHP/.github/main/profile/assets/architecture-vi.gif)](https://github.com/HouHackathon-CHP/.github/blob/main/profile/assets/architecture-vi.gif)

*[Bản SVG tĩnh, có thể phóng to](https://github.com/HouHackathon-CHP/.github/blob/main/profile/assets/architecture-vi.svg) · [Mã nguồn & cách cập nhật sơ đồ](https://github.com/HouHackathon-CHP/.github/tree/main/scripts). Chuyển động minh họa đường đi của yêu cầu và dữ liệu, không phải số liệu giám sát trực tiếp. Các khối thể hiện trách nhiệm, không tương ứng một-một với container hoặc repo.*

- **Người dùng** đăng nhập trực tiếp Keycloak bằng OIDC + PKCE; yêu cầu nghiệp vụ đi qua Gateway. Gateway xác thực JWT hoặc credential ứng dụng, kiểm tra tenant/scope rồi tạo ngữ cảnh tin cậy cho service phía sau.
- **Data Service** cung cấp records, objects, registry ứng dụng, audit, xuất lịch sử và báo cáo. **Workflow Service** thực thi hồ sơ/gói, task và quy trình Flowable BPMN; giữ tương thích workflow JSON cũ.
- **PostgreSQL** lưu dữ liệu tác nghiệp của Identity, Data và Workflow. **SeaweedFS** cung cấp S3; tệp được ClamAV quét trước khi lưu. Lịch sử xuất sang **Parquet**, truy vấn bằng **DuckDB**, có manifest ký Ed25519 và chuỗi băm để kiểm chứng.
- **AI provider nằm ngoài Core.** Core cung cấp API phân loại dùng chung; `opencity-ai` triển khai bằng E5. OpenCity còn gọi các API chuyên biệt để phân luồng phản ánh, nhận dạng giọng nói PhoWhisper và đọc biên nhận VieNeu-TTS khi được cấu hình.

### Ánh xạ ba tầng và H-P-D-I

Tầng là trách nhiệm kiến trúc, không phải cách xếp frontend → backend → database. Một repo có thể triển khai nhiều trách nhiệm.

| Tầng theo khung DX-OS | Phần đã triển khai |
| --- | --- |
| **1 · Dịch vụ lõi** | Keycloak, Gateway FastAPI, Data/Workflow API, bộ thực thi gói, PostgreSQL, SeaweedFS, ClamAV, Flowable và backup/restore. |
| **2 · Năng lực dùng chung** | Giao diện hồ sơ/task `/apps`, quản lý kết nối `/admin/connections`, dữ liệu/kiểm chứng `/admin/data`, form theo metadata và API phân loại tư vấn. Giao diện nằm ở client; Core vẫn headless. |
| **3 · Nghiệp vụ chuyên ngành** | OpenCity cho dịch vụ đô thị; ProcureFlow cho đề nghị mua sắm nội bộ. Quy tắc và trải nghiệm chuyên ngành nằm ở ứng dụng/gói; ProcureFlow nằm trong `dxos-core/examples/procureflow/`. |

| Không gian | Minh họa trong hệ thống |
| --- | --- |
| **H · Human** | Đăng nhập tập trung, giao diện theo vai trò, portal và ứng dụng Android cho công dân. |
| **P · Process** | Form, hồ sơ, task, phân quyền chuyển bước, revision của gói và SLA bằng BPMN. |
| **D · Data** | Dữ liệu theo tenant, WebGIS/dashboard, audit và truy từ báo cáo Parquet về sự kiện nguồn. |
| **I · Intelligence** | Phân loại E5 với nhãn/ví dụ do ứng dụng cung cấp; các năng lực giọng nói ở provider. Kết quả AI chỉ tư vấn, người dùng quyết định thao tác. |

Đây là các năng lực đã có trong nguyên mẫu, không phải tuyên bố đã triển khai toàn bộ khung H-P-D-I.

## Hai cách mở rộng trên cùng Core

| | OpenCity · ứng dụng kết nối API | ProcureFlow · gói Plug & Play |
| --- | --- | --- |
| **Mục đích** | Dịch vụ đô thị, bản đồ và tích hợp dữ liệu bên ngoài. | Mua sắm nội bộ và phê duyệt nhiều vai trò. |
| **Mã nghiệp vụ** | Backend FastAPI, web React và Android Kotlin riêng. | Manifest, form, role và BPMN; portal riêng gọi trực tiếp Core. |
| **Hợp đồng** | `dxos.connection.v1`, credential theo scope, `/api/opencity`. | `dxos.bizapp.v1`, cài gói theo tenant, `/api/apps`. |
| **Dữ liệu** | Records/workflow ở Core; SQLite cho các phân hệ chuyên ngành. | Hồ sơ, revision và workflow ở Core; không có backend hay DB nghiệp vụ riêng. |
| **Vòng đời** | Đăng ký/nâng cấp, bật/tắt kết nối, cấp/thu hồi credential. Backend ứng dụng được triển khai riêng. | Cài/nâng cấp, vô hiệu hóa, kích hoạt lại; hồ sơ cũ giữ revision và lịch sử. |

Registry không tự triển khai container ứng dụng. `EXTRA_UPSTREAMS` vẫn hỗ trợ cấu hình tích hợp cũ; ứng dụng đã đăng ký được Gateway tra registry khi xử lý yêu cầu.

### ProcureFlow: ví dụ Plug & Play trong Core

**Lập đề nghị → kiểm tra ngân sách → phê duyệt → mua hàng → nghiệm thu.**

Tách vai trò người đề nghị, tài chính, người phê duyệt và mua hàng; có nhánh từ chối và quá hạn. Vô hiệu hóa gói chặn tạo hồ sơ mới, giữ lịch sử và cho hồ sơ đang chạy tiếp tục theo revision đã ghim.

[CI của ProcureFlow](https://github.com/HouHackathon-CHP/dxos-core/actions/workflows/procureflow.yml) chạy với Core, không bật dịch vụ OpenCity. Bài kiểm thử kiểm tra cài/chạy/tắt/cài lại, cách ly role/tenant, retry, revision, timer và audit; đối chiếu Git working tree cùng thời điểm khởi chạy container để xác nhận không sửa hoặc restart Core trong vòng đời gói.

[Chạy demo ProcureFlow](https://github.com/HouHackathon-CHP/dxos-core/tree/main/examples/procureflow#readme) · [Xem gói nghiệp vụ](https://github.com/HouHackathon-CHP/dxos-core/tree/main/examples/procureflow/package)

### OpenCity: ứng dụng dịch vụ đô thị

- Phản ánh hiện trường, điều phối theo đơn vị, SLA, bản đồ và dashboard xử lý.
- Phản ánh thủ tục hành chính, kiến nghị doanh nghiệp, lịch hẹn, khảo sát, tin tức và cảnh báo.
- Tra cứu AQI từ WAQI, xe buýt và tiện ích địa phương từ OSM; mô phỏng giao thông từ dữ liệu SUMO của nhóm.
- Web React/TypeScript + MapLibre; ứng dụng công dân Android bằng Kotlin/Jetpack Compose.
- AI tiếng Việt hỗ trợ văn bản, phản ánh trùng lặp và giọng nói; nghiệp vụ quyết định quyền và hành động.

Không phải mọi tiện ích trong danh mục đều là tích hợp chính thức hoặc có dữ liệu trực tiếp. Mỗi nguồn dữ liệu/API có phạm vi và điều kiện sử dụng riêng.

## Các repository

| Repository | Trách nhiệm |
| --- | --- |
| [dxos-core](https://github.com/HouHackathon-CHP/dxos-core) | API nền tảng, identity, registry, records/objects, workflow, audit và kho lịch sử. |
| [opencity-backend](https://github.com/HouHackathon-CHP/opencity-backend) | API và dữ liệu nghiệp vụ đô thị, kết nối các dịch vụ Core/AI. |
| [opencity-frontend](https://github.com/HouHackathon-CHP/opencity-frontend) | Cổng web công dân, vận hành và console quản trị. |
| [opencity-mobile](https://github.com/HouHackathon-CHP/opencity-mobile) | Ứng dụng Android công dân bằng Kotlin/Compose. |
| [opencity-ai](https://github.com/HouHackathon-CHP/opencity-ai) | Provider E5, PhoWhisper, VieNeu-TTS và API phân loại dùng chung. |
| [opencity-documents](https://github.com/HouHackathon-CHP/opencity-documents) | Tài liệu kỹ thuật, cài đặt, API, vận hành và giấy phép. |
| [.github](https://github.com/HouHackathon-CHP/.github) | Hồ sơ tổ chức, sơ đồ kiến trúc và mẫu cộng đồng. |

## Bắt đầu và kiểm thử

| Muốn làm gì? | Hướng dẫn |
| --- | --- |
| Chạy nền tảng Core | [README Core](https://github.com/HouHackathon-CHP/dxos-core#readme) |
| Demo một gói không dùng OpenCity | [ProcureFlow](https://github.com/HouHackathon-CHP/dxos-core/tree/main/examples/procureflow#readme) |
| Dựng OpenCity | [Backend/Compose](https://github.com/HouHackathon-CHP/opencity-backend#readme) · [Web](https://github.com/HouHackathon-CHP/opencity-frontend#readme) · [Android](https://github.com/HouHackathon-CHP/opencity-mobile#readme) |
| Cấu hình và chạy AI | [AI README](https://github.com/HouHackathon-CHP/opencity-ai#readme) |
| Tra cứu tài liệu tổng hợp | [Documentation](https://houhackathon-chp.github.io/opencity-documents/) |

Mặc định local: **Gateway/Core Swagger** `http://localhost:8000/docs`, **OpenCity Swagger** `http://localhost:8000/api/opencity/docs`, **Keycloak** `http://localhost:8081`. OpenCity web và ProcureFlow portal cùng dùng origin demo `http://localhost:3000`; chạy từng portal hoặc cấu hình origin/client tương ứng nếu chạy song song.

Đọc biến môi trường mẫu và yêu cầu công cụ trong README của từng repo. Không ghi đè `.env` đang có; tài khoản/mật khẩu demo nằm trong file local đã gitignore. CI của từng repo kiểm tra mã, build, giấy phép và các bài tích hợp phù hợp với thành phần đó.

## Phạm vi kỹ thuật và giấy phép

- JWT/RBAC/tenant/scope và service nội bộ là các kiểm soát hiện có; Gateway hiện là FastAPI, chưa phải APISIX hay một hệ Zero-Trust/WAF hoàn chỉnh.
- Audit có chuỗi băm và checkpoint ký. Bảo đảm bắt đầu khi bật audit; cần ghim public key/checkpoint độc lập để phát hiện rollback toàn bộ kho. Đây không phải WORM hay sổ cái phân tán.
- Parquet là bản chụp lịch sử tích lũy trên volume riêng; báo cáo đọc file qua DuckDB. Chưa xóa lịch sử nóng; giới hạn hiện tại là 50.000 sự kiện mỗi nguồn/bản chụp.
- Runtime gói hỗ trợ grammar BPMN được giới hạn, không chạy plugin code tùy ý. Các năng lực như OCR/RAG dùng chung, NGSI-LD/MQTT và BI bên ngoài cần được phát triển thêm.

Mã do nhóm phát triển dùng **Apache-2.0**. Thành phần bên thứ ba, model và dữ liệu giữ giấy phép/điều kiện riêng; xem inventory trong từng repo, chẳng hạn [Core license audit](https://github.com/HouHackathon-CHP/dxos-core/blob/main/docs/license-audit.md). SPDX/REUSE, SBOM và kiểm tra dependency hỗ trợ rà soát, không chứng minh toàn bộ image/dataset đều có giấy phép OSI.

## Nhóm và đóng góp

**HouHackathon-CHP · Trường Đại học Mở Hà Nội · OLP 2026**

[Trương Ngọc Hiểu](https://github.com/hieutnago) · [Trần Trọng Chiến](https://github.com/blueMonkey23) · [Nguyễn Hà Phương](https://github.com/ourstorycomic)

Đọc `CONTRIBUTING.md` và `SECURITY.md` trong repo liên quan, mở issue mô tả bài toán hoặc gửi PR kèm kiểm thử. Với lỗ hổng bảo mật, dùng kênh báo cáo riêng được nêu trong chính sách bảo mật thay vì công khai thông tin khai thác.

[Website OpenCity](https://opencity.id.vn/) · [Tài liệu](https://houhackathon-chp.github.io/opencity-documents/) · [Liên hệ](mailto:hotro@opencity.id.vn)
