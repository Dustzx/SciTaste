"""Build a workstation-only VSIX. Only the trusted local helper location varies."""

import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

base = Path(__file__).resolve().parent
package = json.loads((base / "package.json").read_text())
target = base.parent / ".local" / ("desktop-failover-" + package["version"] + ".vsix")
with ZipFile(target, "w", ZIP_DEFLATED) as archive:
    for name in ("extension.js", "package.json"):
        archive.write(base / name, "extension/" + name)
    archive.writestr(
        "extension/local.json", json.dumps({"helper": str(base.parent / "desktop_failover.py")})
    )
    archive.writestr(
        "[Content_Types].xml",
        """<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="json" ContentType="application/json"/>
<Default Extension="js" ContentType="application/javascript"/>
<Default Extension="vsixmanifest" ContentType="text/xml"/>
</Types>""",
    )
    archive.writestr(
        "extension.vsixmanifest",
        f'''<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
<Metadata><Identity Language="en-US" Id="{package["name"]}" Version="{package["version"]}" Publisher="{package["publisher"]}"/>
<DisplayName>{package["displayName"]}</DisplayName><Description>Local desktop quota failover</Description>
<Categories>Other</Categories><Properties><Property Id="Microsoft.VisualStudio.Code.Engine" Value="{package["engines"]["vscode"]}"/></Properties></Metadata>
<Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation><Dependencies/>
<Assets><Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/></Assets>
</PackageManifest>''',
    )
print(target)
