# Hướng dẫn cài đặt BA Assistant

## 1. Chuẩn bị

- Claude Code: tab **Code** trong app Claude desktop, hoặc lệnh `claude` trong terminal.
- git: cần để cài plugin (Claude Code tải plugin từ GitHub bằng git) và khi thêm repo GitHub. macOS: `xcode-select --install`. Windows: `winget install Git.Git`.
- Không cần cài Python hay bất kỳ phần mềm nào khác: plugin không có script, Claude tự quản lý thư viện bằng công cụ đọc/ghi file của nó.

## 2. Cài plugin

Gõ lần lượt hai dòng này trong Claude Code:

```
/plugin marketplace add thanhngoc541/ba-assistant
/plugin install ba@ba-assistant
```

Mở phiên mới (hoặc chạy `/reload-plugins`) để các lệnh `/ba:...` xuất hiện.

## 3. Chạy `/ba:setup`

Lệnh này in ra checklist: cái gì đã chạy, cái gì còn thiếu, kèm các bước cài cho từng connection bị thiếu. Sửa xong bạn báo lại, plugin sẽ kiểm tra lại.

```
✅ git
❌ GitHub: chưa đăng nhập            → cần cho repo private
✅ Atlassian: site acme.atlassian.net
⚠️ Google Drive: chưa kết nối        → chỉ cần khi thêm Google Docs
❌ Slack: chưa kết nối               → cần cho bản tin buổi sáng
```

- ❌: thiếu và đang cần (bạn đã thêm tài liệu loại đó, hoặc đang bật bản tin).
- ⚠️: chưa kết nối nhưng chưa cần.

Xem lại checklist bất cứ lúc nào: `/ba:setup check`.

## 4. Các connection

Ngoài git, không có gì bắt buộc để bắt đầu. Mỗi connection chỉ cần khi bạn dùng tính năng tương ứng.

| Connection | Dùng cho | Cách cài |
|---|---|---|
| GitHub | Repo private | Cài GitHub CLI (`brew install gh` hoặc `winget install GitHub.cli`), chạy `gh auth login`. Hoặc `/plugin install github@claude-plugins-official`, hoặc connector GitHub trong app Claude |
| Atlassian (Jira + Confluence) | Trang Confluence, đọc/tạo ticket Jira, bản tin | App Claude: thêm connector Atlassian (xem bên dưới). Terminal: `/plugin install atlassian@claude-plugins-official`, hoặc `claude mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp`, mở lại Claude Code, gõ `/mcp` để đăng nhập |
| Google Drive | Google Docs, Sheets, Slides | Thêm connector Google Drive (xem bên dưới). File phải được share cho tài khoản Google bạn đăng nhập |
| Slack | Bản tin Jira buổi sáng | Thêm connector Slack (xem bên dưới), hoặc `/plugin install slack@claude-plugins-official`. Bạn phải là thành viên của channel nhận bản tin |
| Artifacts | Artifact của Claude | Có sẵn trong app Claude |
| Scheduled tasks | Tự động sync, lịch 8:00 | Có sẵn trong app desktop (app phải đang mở lúc 8:00), hoặc `/schedule` trong Claude Code |

**Cách thêm connector trong app Claude:** trong khung chat bấm **+** → **Connectors** → **Manage connectors** (hoặc mở https://claude.ai/customize/connectors), bấm **+**, chọn connector cần dùng, rồi **Connect** và đăng nhập. Connector đã thêm vào tài khoản Claude cũng dùng được trong Claude Code khi đăng nhập cùng tài khoản.

Bạn tự đăng nhập trong cửa sổ đăng nhập của từng dịch vụ. Plugin không bao giờ hỏi mật khẩu hay token trong chat. Nếu công ty quản lý connector, admin cần thêm trước ở Organization settings → Connectors → Browse connectors.

Chi tiết đầy đủ (tiếng Anh): [plugins/ba/references/connections.md](../plugins/ba/references/connections.md)

## 5. Thêm tài liệu đầu tiên

```
/ba:add-source https://github.com/acme/product-docs
/ba:add-source https://acme.atlassian.net/wiki/spaces/PRD/pages/123456/Checkout
/ba:add-source ./docs/pricing-rules.md
```

Nếu tài liệu cần một connection bạn chưa có, plugin sẽ dừng lại, nói rõ thiếu cái gì và đưa các bước cài. Cài xong bạn báo lại, plugin thêm tài liệu, đọc và viết bản tóm tắt: tài liệu này là gì và nên dùng vào việc gì.

Khi tài liệu thay đổi: `/ba:sync-sources`.

## 6. Tự động sync

Chạy `/ba:setup sync` để đặt lịch tự kiểm tra thay đổi: mỗi ngày làm việc lúc 07:30 (mặc định), mỗi 6 giờ, mỗi giờ, mỗi tuần, hoặc chu kỳ bạn tự chọn. Có thể gõ thẳng, ví dụ `/ba:setup sync 6h`. Mỗi lần chạy, plugin đọc lại phần thay đổi, cập nhật bản tóm tắt và ghi kết quả vào `sync-log.md`; nếu muốn, nó gửi một tin Slack ngắn khi có thay đổi. Tắt: `/ba:setup sync off`.

- Nhanh nhất là mỗi giờ, vì mỗi lần chạy đều tốn lượt dùng Claude của bạn.
- Lịch chạy trên máy bạn chỉ hoạt động khi app Claude đang mở và máy không ngủ. Lần bị lỡ sẽ bị bỏ qua.
- Không đặt lịch thì mỗi lệnh `/ba:...` vẫn nhắc tài liệu nào đã hơn 7 ngày chưa kiểm tra.

Các lệnh khác: `/ba:help` để xem tổng quan và gợi ý bước tiếp theo; `/ba:impact <thay đổi>` để xem một thay đổi ảnh hưởng tới rule, tài liệu và ticket nào.

## 7. Tùy chỉnh

Chạy `/ba:customize` rồi nói điều bạn muốn, ví dụ: "luôn viết bằng tiếng Việt", "dùng definition of ready của team mình", "thêm label `ba-reviewed` vào mọi ticket", "đưa mục blocker lên đầu bản tin".

Tùy chỉnh được: ngôn ngữ, quy ước và thuật ngữ của team, mẫu ticket và definition of ready, các field Jira mặc định (loại issue, label, component, tiền tố tiêu đề), mẫu bản tóm tắt tài liệu, bố cục bản tin và báo cáo impact. Tùy chỉnh được lưu trong thư mục thư viện nên không bị mất khi cập nhật plugin. Quay về mặc định: `/ba:customize reset <mục>`.

Không tùy chỉnh được: plugin luôn hỏi bạn trước khi tạo/sửa ticket Jira hay gửi Slack, và không bịa thông tin.

## 8. Bản tin Jira lúc 8:00

Chạy `/ba:setup digest`. Plugin cho bạn xem bản tin mẫu, hỏi channel và giờ, rồi mới tạo lịch. Tắt: `/ba:setup digest off`.

## Dùng với Codex, Gemini CLI, Antigravity, Grok Build

Các skill là Agent Skills chuẩn nên dùng được ngoài Claude Code. Cần Node 18 trở lên, rồi chạy một lệnh:

```bash
npx github:thanhngoc541/ba-assistant
```

Lệnh này chép skill vào `~/.agents/skills` (Codex, Gemini CLI và Grok Build đều đọc thư mục này) với tên bắt đầu bằng `ba-`. Thêm `--project` để cài vào repo hiện tại, `--target gemini` cho Antigravity CLI, `--uninstall` để gỡ.

Mở phiên mới rồi gọi skill: Codex gõ `$ba-setup`; Grok Build gõ `/ba-setup`; Gemini CLI và Antigravity thì nói bằng lời ("set up the BA assistant").

Khác với Claude Code:

- **Kết nối là MCP server** bạn tự thêm vào agent. Jira và Confluence dùng server của Atlassian (`https://mcp.atlassian.com/v2/mcp`). Slack và Google Drive dùng server công ty bạn cung cấp; nếu không có thì thêm tài liệu dạng file xuất ra.
- **Không có lịch tự động sẵn.** Tự động sync và bản tin 8:00 cần một job trong bộ lập lịch của hệ điều hành gọi agent; guide có lệnh cho từng agent.
- **Không có nhắc đầu phiên, nút bấm và artifact của Claude.**

Mức độ kiểm tra: lệnh cài có test tự động. Các skill mới chỉ được chạy trên Claude Code; lệnh cho agent khác lấy từ tài liệu của họ (tháng 12/2026).

Chi tiết (tiếng Anh): [other-agents.md](../plugins/ba/references/other-agents.md)

## Cập nhật / gỡ

```
/plugin marketplace update ba-assistant
/plugin uninstall ba@ba-assistant
```

Thư viện tài liệu trong `~/.ba-assistant` vẫn được giữ lại khi gỡ plugin.
