# Tao tool moi tu Streamlit Kit bang mot dong lenh (Windows PowerShell) - khong bat buoc co Git:
#   irm https://raw.githubusercontent.com/dducnv/streamlit-kit/stable/install.ps1 | iex
# Tuy chon (bien moi truong, dat truoc khi chay):
#   $env:STREAMLIT_KIT_NAME = "Tool Bao Cao"   ten tool (khong hoi lai)
#   $env:STREAMLIT_KIT_DIR  = "D:\Projects"    thu muc cha, mac dinh C:\Projects
#   $env:STREAMLIT_KIT_NO_GIT = "1"            tai ban nen ke ca khi may co Git
#   $env:STREAMLIT_KIT_NO_RUN = "1"            khong hoi mo tool sau khi tai
# Co Git: tai bang git clone -> tool tu luu phien ban va nhan cap nhat khung.
# Khong co Git: tai ban nen (zip) -> tool van chay; cai Git sau de co cac tinh nang tren.
# Chu tren man hinh viet khong dau: PowerShell cu tren Windows hay loi font chu co dau.

function Install-StreamlitKit {
    $ErrorActionPreference = 'Stop'
    $ProgressPreference = 'SilentlyContinue'   # Invoke-WebRequest nhanh hon nhieu khi tat thanh tien trinh
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

    $repo = 'dducnv/streamlit-kit'
    $branch = 'stable'
    $parent = if ($env:STREAMLIT_KIT_DIR) { $env:STREAMLIT_KIT_DIR } else { 'C:\Projects' }
    $interactive = [Environment]::UserInteractive -and -not $env:CI

    Write-Host ''
    Write-Host '== Streamlit Kit - tao tool moi ==' -ForegroundColor Cyan
    Write-Host ''

    if ($parent -match 'OneDrive') {
        Write-Host "[CANH BAO] $parent nam trong OneDrive - de loi khi cai dat. Nen dung C:\Projects." -ForegroundColor Yellow
    }

    $name = $env:STREAMLIT_KIT_NAME
    if (-not $name -and $interactive) { $name = Read-Host 'Ten tool (vd: Tool Bao Cao)' }
    $slug = ConvertTo-KitSlug $name
    $target = Join-Path $parent $slug

    if (Test-Path $target) {
        Write-Host "[LOI] Thu muc $target da co. Chay lai va chon ten khac." -ForegroundColor Red
        return
    }
    New-Item -ItemType Directory -Force -Path $parent | Out-Null

    $useGit = (-not $env:STREAMLIT_KIT_NO_GIT) -and (Get-Command git -ErrorAction SilentlyContinue)
    if ($useGit) {
        Write-Host "Dang tai khung bang Git vao $target ..."
        git clone --quiet --branch $branch --single-branch "https://github.com/$repo.git" $target
        if ($LASTEXITCODE -ne 0) {
            Write-Host '[LOI] Khong tai duoc khung (kiem tra mang roi chay lai).' -ForegroundColor Red
            return
        }
    } else {
        Write-Host "Dang tai khung (ban nen) vao $target ..."
        $tmp = Join-Path ([IO.Path]::GetTempPath()) ("streamlit-kit-" + [Guid]::NewGuid().ToString('N'))
        $zip = "$tmp.zip"
        try {
            Invoke-WebRequest -UseBasicParsing -Uri "https://codeload.github.com/$repo/zip/refs/heads/$branch" -OutFile $zip
            Expand-Archive -Path $zip -DestinationPath $tmp -Force
            $inner = Get-ChildItem -Path $tmp -Directory | Select-Object -First 1
            New-Item -ItemType Directory -Force -Path $target | Out-Null
            Get-ChildItem -Path $inner.FullName -Force | Move-Item -Destination $target -Force
        } catch {
            Write-Host "[LOI] Khong tai duoc khung (kiem tra mang roi chay lai): $($_.Exception.Message)" -ForegroundColor Red
            if (Test-Path $target) { Remove-Item -Recurse -Force $target }
            return
        } finally {
            Remove-Item -Recurse -Force $tmp, $zip -ErrorAction SilentlyContinue
        }
    }
    if (-not (Test-Path (Join-Path $target 'app.py'))) {
        Write-Host '[LOI] Tai xong nhung thieu file app.py - chay lai thu.' -ForegroundColor Red
        return
    }

    Write-Host ''
    Write-Host "[OK] Da tao tool tai: $target" -ForegroundColor Green
    if (-not $useGit) {
        Write-Host ''
        Write-Host 'Luu y: may chua co Git nen tool chua tu luu phien ban va chua nhan cap nhat khung.' -ForegroundColor Yellow
        Write-Host '  Cai Git: winget install -e --id Git.Git  (dong PowerShell, mo lai)'
        Write-Host '  roi nho AI "lien ket tool voi khung goc".'
    }
    Write-Host ''
    Write-Host 'Buoc tiep theo:'
    Write-Host '  1. Mo thu muc tren bang cong cu AI (Claude Code, Cursor, Codex...).'
    Write-Host '  2. Noi voi AI: "Lam theo AGENTS.md. Toi muon lam tool: <mo ta viec ban muon tu dong hoa>"'
    Write-Host "  3. Mo tool: nhay dup run.bat trong $target"
    Write-Host ''

    if ($interactive -and -not $env:STREAMLIT_KIT_NO_RUN) {
        $answer = Read-Host 'Cai dat va mo tool mau ngay bay gio? [Y/n]'
        if ($answer -notmatch '^[nN]') {
            Start-Process -FilePath (Join-Path $target 'run.bat') -WorkingDirectory $target
        }
    }
}

# "Tool Bao Cao" / "Tool Báo Cáo" -> "tool-bao-cao"
function ConvertTo-KitSlug([string]$text) {
    if (-not $text) { return 'tool-moi' }
    $s = $text.Trim().ToLowerInvariant().Replace([string][char]0x0111, 'd')
    $decomposed = $s.Normalize([Text.NormalizationForm]::FormD)
    $sb = New-Object Text.StringBuilder
    foreach ($c in $decomposed.ToCharArray()) {
        if ([Globalization.CharUnicodeInfo]::GetUnicodeCategory($c) -ne [Globalization.UnicodeCategory]::NonSpacingMark) {
            [void]$sb.Append($c)
        }
    }
    $slug = ($sb.ToString() -replace '[^a-z0-9]+', '-').Trim('-')
    if (-not $slug) { return 'tool-moi' }
    return $slug
}

Install-StreamlitKit
