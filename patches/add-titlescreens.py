#!/usr/bin/env python3
"""Apply the ScreenScraper titlescreen extension to pristine Skyscraper 3.21.1."""
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
staged = {}
def patch(rel, replacements):
    content = staged.get(rel)
    if content is None:
        content = (root / rel).read_text(encoding="utf-8")
    for old, new in replacements:
        count = content.count(old)
        if count != 1:
            raise SystemExit(f"{rel}: expected one patch anchor, found {count}: {old[:100]!r}")
        content = content.replace(old, new, 1)
    staged[rel] = content

def patch_function_end(rel, signature, statement):
    content = staged.get(rel)
    if content is None:
        content = (root / rel).read_text(encoding="utf-8")
    if content.count(signature) != 1:
        raise SystemExit(f"{rel}: expected one function signature: {signature!r}")
    start = content.index(signature)
    opening = content.find("{", start)
    if opening < 0:
        raise SystemExit(f"{rel}: opening brace not found for {signature!r}")
    depth = 0
    closing = -1
    for index in range(opening, len(content)):
        if content[index] == "{":
            depth += 1
        elif content[index] == "}":
            depth -= 1
            if depth == 0:
                closing = index
                break
    if closing < 0:
        raise SystemExit(f"{rel}: matching closing brace not found for {signature!r}")
    content = content[:closing] + statement + content[closing:]
    staged[rel] = content

def commit_patches():
    for rel, content in staged.items():
        (root / rel).write_text(content, encoding="utf-8", newline="\n")
        print(f"Patched {rel}")


patch("src/gameentry.h", [
("        BACKCOVER = 0x20000,\n        ALL = (BACKCOVER << 1) - 1",
 "        BACKCOVER = 0x20000,\n        TITLESCREEN = 0x40000,\n        ALL = (TITLESCREEN << 1) - 1"),
("BACKCOVER | COVER | FANART | MANUAL | MARQUEE |\n                         SCREENSHOT | TEXTURE | VIDEO | WHEEL",
 "BACKCOVER | COVER | FANART | MANUAL | MARQUEE |\n                         SCREENSHOT | TEXTURE | VIDEO | WHEEL | TITLESCREEN"),
("    QByteArray screenshotData = QByteArray();\n    QString screenshotFile = \"\";\n    QString screenshotSrc = \"\";",
 "    QByteArray screenshotData = QByteArray();\n    QString screenshotFile = \"\";\n    QString screenshotSrc = \"\";\n    QByteArray titlescreenData = QByteArray();\n    QString titlescreenFile = \"\";\n    QString titlescreenSrc = \"\";")
])
patch("src/gameentry.cpp", [
("    screenshotData.clear();\n    wheelData.clear();",
 "    screenshotData.clear();\n    titlescreenData.clear();\n    titlescreenFile.clear();\n    titlescreenSrc.clear();\n    wheelData.clear();")
])
patch("src/abstractscraper.h", [
("    virtual void getScreenshot(GameEntry &game);\n", "    virtual void getScreenshot(GameEntry &game);\n    virtual void getTitlescreen(GameEntry &) {};\n")
])
patch("src/abstractscraper.cpp", [
("        case GameEntry::Elem::WHEEL:\n", "        case GameEntry::Elem::TITLESCREEN:\n            if (config->cacheTitlescreens) {\n                getTitlescreen(game);\n            }\n            break;\n        case GameEntry::Elem::WHEEL:\n")
])
patch("src/screenscraper.h", [
("    void getScreenshot(GameEntry &game) override;\n", "    void getScreenshot(GameEntry &game) override;\n    void getTitlescreen(GameEntry &game) override;\n")
])
patch("src/screenscraper.cpp", [
('QList<QString>({"ss", "sstitle"})', 'QList<QString>({"ss"})'),
("void ScreenScraper::getWheel(GameEntry &game) {",
 "void ScreenScraper::getTitlescreen(GameEntry &game) {\n"
 "    const QJsonArray medias = jsonObj[\"medias\"].toArray();\n"
 "    QStringList mediaTypes;\n"
 "    for (const auto &media : medias) {\n"
 "        mediaTypes.append(media.toObject()[\"type\"].toString());\n"
 "    }\n"
 "    const QString url = getJsonText(medias, REGION, QList<QString>({\"sstitle\"}));\n"
 "    qInfo().noquote() << \"[Titlescreen] game:\" << game.title\n"
 "                      << \"medias:\" << medias.size()\n"
 "                      << \"types:\" << mediaTypes.join(\",\")\n"
 "                      << \"sstitle URL found:\" << !url.isEmpty();\n"
 "    if (url.isEmpty()) {\n"
 "        qInfo().noquote() << \"[Titlescreen] no sstitle media for\" << game.title;\n"
 "        return;\n"
 "    }\n"
 "    for (int attempt = 1; attempt <= RETRIESMAX; ++attempt) {\n"
 "        limiter.exec();\n"
 "        netComm->request(url);\n"
 "        q.exec();\n"
 "        const QByteArray imageData = netComm->getData();\n"
 "        QImage image;\n"
 "        const auto error = netComm->getError(config->verbosity);\n"
 "        if (error == QNetworkReply::NoError && imageData.size() >= MINARTSIZE &&\n"
 "            image.loadFromData(imageData)) {\n"
 "            game.titlescreenData = imageData;\n"
 "            qInfo() << \"[Titlescreen] download OK; bytes:\" << imageData.size();\n"
 "            return;\n"
 "        }\n"
 "        qWarning() << \"[Titlescreen] download failed; attempt:\" << attempt\n"
 "                   << \"error:\" << error << \"bytes:\" << imageData.size();\n"
 "    }\n"
 "}\n\n"
 "void ScreenScraper::getWheel(GameEntry &game) {")
])
patch_function_end("src/screenscraper.cpp",
                   "void ScreenScraper::getGameData(GameEntry &game)",
                   "\n  if (config->cacheTitlescreens) {\n    getTitlescreen(game);\n  }\n")
patch("src/cache.h", [
('    int screenshots;\n    int wheels;', '    int screenshots;\n    int titlescreens;\n    int wheels;')
])
patch("src/cache.cpp", [
('{"ReleaseDates", 0}, {"Covers", 0},     {"Screenshots", 0},', '{"ReleaseDates", 0}, {"Covers", 0},     {"Screenshots", 0},\n        {"Titlescreens", 0},'),
('        resTotals["Screenshots"] += it.value().screenshots;', '        resTotals["Screenshots"] += it.value().screenshots;\n        resTotals["Titlescreens"] += it.value().titlescreens;'),
('        resCountsMap[source].screenshots++;', '        resCountsMap[source].screenshots++;\n    } else if (type == "titlescreen") {\n        resCountsMap[source].titlescreens++;')
])
patch("src/cache.cpp", [
('const QStringList NO_RESIZE_MEDIA = {"fanart", "manual", "backcover"};',
 'const QStringList NO_RESIZE_MEDIA = {"fanart", "manual", "backcover", "titlescreen"};'),
('QStringList binTypes = {"cover", "screenshot", "wheel", "marquee",\n                            "texture"};',
 'QStringList binTypes = {"cover", "screenshot", "titlescreen", "wheel", "marquee",\n                            "texture"};'),
('        {"screenshot", !entry.screenshotData.isEmpty()},',
 '        {"screenshot", !entry.screenshotData.isEmpty()},\n        {"titlescreen", !entry.titlescreenData.isEmpty()},'),
('            } else if (resource.type == "wheel") {',
 '            } else if (resource.type == "titlescreen") {\n                imageData = &entry.titlescreenData;\n            } else if (resource.type == "wheel") {')
])

patch("src/settings.h", [
("        {\"cacheScreenshots\",        QPair<QString, int>(\"bool\", CfgType::MAIN | CfgType::PLATFORM |                     CfgType::SCRAPER )},\n", "        {\"cacheScreenshots\",        QPair<QString, int>(\"bool\", CfgType::MAIN | CfgType::PLATFORM |                     CfgType::SCRAPER )},\n        {\"cacheTitlescreens\",       QPair<QString, int>(\"bool\", CfgType::MAIN | CfgType::PLATFORM |                     CfgType::SCRAPER )},\n"),
("    bool cacheScreenshots = true;\n    bool skipExistingScreenshots = false;",
 "    bool cacheScreenshots = true;\n    bool skipExistingScreenshots = false;\n    bool cacheTitlescreens = false;\n    bool skipExistingTitlescreens = false;"),
("    QString screenshotsFolder = \"\";",
 "    QString screenshotsFolder = \"\";\n    QString titlescreensFolder = \"\";")
])
patch("src/settings.cpp", [
('            if (k == "cacheScreenshots") {\n                config->cacheScreenshots = v;\n                continue;\n            }',
 '            if (k == "cacheScreenshots") {\n                config->cacheScreenshots = v;\n                continue;\n            }\n            if (k == "cacheTitlescreens") {\n                config->cacheTitlescreens = v;\n                continue;\n            }'),
('    } else if (flag == "skipexistingscreenshots") {\n        config->skipExistingScreenshots = true;',
 '    } else if (flag == "skipexistingscreenshots") {\n        config->skipExistingScreenshots = true;\n    } else if (flag == "skipexistingtitlescreens") {\n        config->skipExistingTitlescreens = true;')
])
patch("src/abstractfrontend.h", [
('    virtual QString getScreenshotsFolder() { return QString(); };',
 '    virtual QString getScreenshotsFolder() { return QString(); };\n    virtual QString getTitlescreensFolder() { return QString(); };')
])
patch("src/abstractfrontend.cpp", [
('    case GameEntry::SCREENSHOT:\n        fp = getScreenshotsFolder();\n        break;',
 '    case GameEntry::SCREENSHOT:\n        fp = getScreenshotsFolder();\n        break;\n    case GameEntry::TITLESCREEN:\n        fp = getTitlescreensFolder();\n        break;'),
('    if (!config->backcovers)\n        toCopy ^= GameEntry::BACKCOVER;',
 '    if (!config->cacheTitlescreens)\n        toCopy &= ~GameEntry::TITLESCREEN;\n    if (!config->backcovers)\n        toCopy ^= GameEntry::BACKCOVER;'),
('    if (GameEntry::SCREENSHOT & toCopy) {',
 '    if (GameEntry::TITLESCREEN & toCopy) {\n        MediaProps m = MediaProps(GameEntry::TITLESCREEN, game.titlescreenData,\n                                  game.titlescreenFile, config->skipExistingTitlescreens);\n        medias.append(m);\n    }\n    if (GameEntry::SCREENSHOT & toCopy) {')
])
patch("src/emulationstation.h", [
('    QString getScreenshotsFolder() override;',
 '    QString getScreenshotsFolder() override;\n    QString getTitlescreensFolder() override;')
])
patch("src/emulationstation.cpp", [
('QString EmulationStation::getScreenshotsFolder() {\n    return config->mediaFolder % "/screenshots";\n}',
 'QString EmulationStation::getScreenshotsFolder() {\n    return config->mediaFolder % "/screenshots";\n}\n\nQString EmulationStation::getTitlescreensFolder() {\n    return config->mediaFolder % "/titlescreens";\n}'),
('GameEntry::Types(GameEntry::MARQUEE | GameEntry::SCREENSHOT |\n                         GameEntry::VIDEO | GameEntry::WHEEL);',
 'GameEntry::Types(GameEntry::MARQUEE | GameEntry::SCREENSHOT |\n                         GameEntry::TITLESCREEN | GameEntry::VIDEO | GameEntry::WHEEL);')
])
patch("src/esde.cpp", [
('GameEntry::MARQUEE | GameEntry::SCREENSHOT |\n                            GameEntry::VIDEO | GameEntry::WHEEL);',
 'GameEntry::MARQUEE | GameEntry::SCREENSHOT | GameEntry::TITLESCREEN |\n                            GameEntry::VIDEO | GameEntry::WHEEL);')
])
patch("src/skyscraper.cpp", [
('config.screenshotsFolder = frontend->getScreenshotsFolder();',
 'config.screenshotsFolder = frontend->getScreenshotsFolder();\n    config.titlescreensFolder = frontend->getTitlescreensFolder();'),
('config.backcoversFolder};', 'config.backcoversFolder, config.titlescreensFolder};')
])


# Complete the frontend copy pipeline: titlescreens are standalone image media.
patch("src/gameentry.h", [
("BACKCOVER | COVER | FANART | MARQUEE | SCREENSHOT | TEXTURE | WHEEL);",
 "BACKCOVER | COVER | FANART | MARQUEE | SCREENSHOT | TEXTURE | WHEEL | TITLESCREEN);")
])
patch("src/abstractfrontend.cpp", [
("    if (drop & GameEntry::SCREENSHOT)\n        game.screenshotFile.clear();",
 "    if (drop & GameEntry::SCREENSHOT)\n        game.screenshotFile.clear();\n    if (drop & GameEntry::TITLESCREEN) {\n        game.titlescreenFile.clear();\n        game.titlescreenData.clear();\n    }")
])
patch("src/skyscraper.cpp", [
('        ncprintf("  Screenshots:    \'├── \\033[1;32m%s\\033[0m\'\\n",\n                 mediaSubFolderStdStr(config.screenshotsFolder).c_str());',
 '        ncprintf("  Screenshots:    \'├── \\033[1;32m%s\\033[0m\'\\n",\n                 mediaSubFolderStdStr(config.screenshotsFolder).c_str());\n        ncprintf("  Titlescreens:   \'├── \\033[1;32m%s\\033[0m\'\\n",\n                 mediaSubFolderStdStr(config.titlescreensFolder).c_str());')
])


# Restore titlescreen resources from the cache into GameEntry. Without this,
# the frontend copy stage has no image data/file path after the cache pass.
patch("src/cache.cpp", [
('            } else if (type == "wheel") {\n                entry.wheelData = data;',
 '            } else if (type == "titlescreen") {\n                entry.titlescreenData = data;\n                entry.titlescreenSrc = source;\n                entry.titlescreenFile = info.absoluteFilePath();\n            } else if (type == "wheel") {\n                entry.wheelData = data;'),
('{"Cover", game.coverSrc},        {"Screenshot", game.screenshotSrc},',
 '{"Cover", game.coverSrc},        {"Screenshot", game.screenshotSrc},\n        {"Titlescreen", game.titlescreenSrc},')
])


# Add ScreenScraper 3D box as an independent cached/output media resource.
patch("src/gameentry.h", [
("        TITLESCREEN = 0x40000,\n        ALL = (TITLESCREEN << 1) - 1",
 "        TITLESCREEN = 0x40000,\n        BOX3D = 0x80000,\n        ALL = (BOX3D << 1) - 1"),
("SCREENSHOT | TEXTURE | VIDEO | WHEEL | TITLESCREEN);",
 "SCREENSHOT | TEXTURE | VIDEO | WHEEL | TITLESCREEN | BOX3D);"),
("BACKCOVER | COVER | FANART | MARQUEE | SCREENSHOT | TEXTURE | WHEEL | TITLESCREEN);",
 "BACKCOVER | COVER | FANART | MARQUEE | SCREENSHOT | TEXTURE | WHEEL | TITLESCREEN | BOX3D);"),
("    QByteArray coverData = QByteArray();\n    QString coverFile = \"\";\n    QString coverSrc = \"\";",
 "    QByteArray coverData = QByteArray();\n    QString coverFile = \"\";\n    QString coverSrc = \"\";\n    QByteArray box3dData = QByteArray();\n    QString box3dFile = \"\";\n    QString box3dSrc = \"\";")
])
patch("src/gameentry.cpp", [
("(int)(log2((uint)GameEntry::Elem::ALL + 1)) - 1 /* -1 for TEXTURE */;",
 "(int)(log2((uint)GameEntry::Elem::ALL + 1)) - 2 /* -1 for TEXTURE and BOX3D */;")
])
patch("src/gameentry.cpp", [
("    coverData.clear();\n    screenshotData.clear();",
 "    coverData.clear();\n    box3dData.clear();\n    box3dFile.clear();\n    box3dSrc.clear();\n    screenshotData.clear();")
])
patch("src/abstractscraper.h", [
("    virtual void getCover(GameEntry &game);\n",
 "    virtual void getCover(GameEntry &game);\n    virtual void getBox3d(GameEntry &) {};\n")
])
patch("src/abstractscraper.cpp", [
("        case GameEntry::Elem::COVER:\n            if (config->cacheCovers) {\n                getCover(game);\n            }\n            break;",
 "        case GameEntry::Elem::COVER:\n            if (config->cacheCovers) {\n                getCover(game);\n            }\n            break;\n        case GameEntry::Elem::BOX3D:\n            if (config->cacheBox3ds) {\n                getBox3d(game);\n            }\n            break;")
])
patch("src/screenscraper.cpp", [
("    fetchOrder.append(GameEntry::Elem::COVER);\n",
 "    fetchOrder.append(GameEntry::Elem::COVER);\n    fetchOrder.append(GameEntry::Elem::BOX3D);\n")
])
patch("src/screenscraper.h", [
("    void getCover(GameEntry &game) override;\n",
 "    void getCover(GameEntry &game) override;\n    void getBox3d(GameEntry &game) override;\n")
])
patch("src/screenscraper.cpp", [
("void ScreenScraper::getBackcover(GameEntry &game) {",
 "void ScreenScraper::getBox3d(GameEntry &game) {\n"
 "    const QString url = getJsonText(jsonObj[\"medias\"].toArray(), REGION,\n"
 "                                    QList<QString>({\"box-3D\"}));\n"
 "    game.box3dData = downloadImageWithRetry(url);\n"
 "}\n\n"
 "void ScreenScraper::getBackcover(GameEntry &game) {")
])
patch("src/cache.cpp", [
('"cover", "screenshot", "titlescreen", "wheel", "marquee",',
 '"cover", "box3d", "screenshot", "titlescreen", "wheel", "marquee",'),
("{\"cover\", !entry.coverData.isEmpty()},",
 "{\"cover\", !entry.coverData.isEmpty()},\n        {\"box3d\", !entry.box3dData.isEmpty()},"),
("            if (resource.type == \"cover\") {\n                imageData = &entry.coverData;",
 "            if (resource.type == \"cover\") {\n                imageData = &entry.coverData;\n            } else if (resource.type == \"box3d\") {\n                imageData = &entry.box3dData;"),
("            if (type == \"cover\") {\n                entry.coverData = data;",
 "            if (type == \"cover\") {\n                entry.coverData = data;\n            } else if (type == \"box3d\") {\n                entry.box3dData = data;\n                entry.box3dSrc = source;\n                entry.box3dFile = info.absoluteFilePath();")
])
patch("src/settings.h", [
("    QString coversFolder = \"\";",
 "    QString coversFolder = \"\";\n    QString box3dsFolder = \"\";"),
("    bool cacheCovers = true;\n    bool skipExistingCovers = false;",
 "    bool cacheCovers = true;\n    bool skipExistingCovers = false;\n    bool cacheBox3ds = false;\n    bool skipExistingBox3ds = false;"),
("{\"cacheCovers\",             QPair<QString, int>(\"bool\", CfgType::MAIN | CfgType::PLATFORM |                     CfgType::SCRAPER )},",
 "{\"cacheCovers\",             QPair<QString, int>(\"bool\", CfgType::MAIN | CfgType::PLATFORM |                     CfgType::SCRAPER )},\n        {\"cacheBox3ds\",              QPair<QString, int>(\"bool\", CfgType::MAIN | CfgType::PLATFORM |                     CfgType::SCRAPER )},")
])
patch("src/settings.cpp", [
("            if (k == \"cacheCovers\") {\n                config->cacheCovers = v;\n                continue;\n            }",
 "            if (k == \"cacheCovers\") {\n                config->cacheCovers = v;\n                continue;\n            }\n            if (k == \"cacheBox3ds\") {\n                config->cacheBox3ds = v;\n                continue;\n            }"),
("    } else if (flag == \"skipexistingcovers\") {\n        config->skipExistingCovers = true;",
 "    } else if (flag == \"skipexistingcovers\") {\n        config->skipExistingCovers = true;\n    } else if (flag == \"skipexistingbox3ds\") {\n        config->skipExistingBox3ds = true;")
])
patch("src/abstractfrontend.h", [
("    virtual QString getCoversFolder() { return QString(); };",
 "    virtual QString getCoversFolder() { return QString(); };\n    virtual QString getBox3dsFolder() { return QString(); };")
])
patch("src/abstractfrontend.cpp", [
("    case GameEntry::COVER:\n        fp = getCoversFolder();",
 "    case GameEntry::COVER:\n        fp = getCoversFolder();\n        break;\n    case GameEntry::BOX3D:\n        fp = getBox3dsFolder();"),
("    if (GameEntry::BACKCOVER & toCopy) {",
 "    if (GameEntry::BOX3D & toCopy) {\n        MediaProps m = MediaProps(GameEntry::BOX3D, game.box3dData,\n                                  game.box3dFile, config->skipExistingBox3ds);\n        medias.append(m);\n    }\n    if (GameEntry::BACKCOVER & toCopy) {"),
("    if (drop & GameEntry::COVER)\n        game.coverFile.clear();",
 "    if (drop & GameEntry::COVER)\n        game.coverFile.clear();\n    if (drop & GameEntry::BOX3D)\n        game.box3dFile.clear();")
])
patch("src/emulationstation.h", [
("    QString getCoversFolder() override;",
 "    QString getCoversFolder() override;\n    QString getBox3dsFolder() override;")
])
patch("src/emulationstation.cpp", [
("QString EmulationStation::getCoversFolder() {\n    return config->mediaFolder % \"/covers\";\n}",
 "QString EmulationStation::getCoversFolder() {\n    return config->mediaFolder % \"/covers\";\n}\n\nQString EmulationStation::getBox3dsFolder() {\n    return config->mediaFolder % \"/3dboxes\";\n}")
])
patch("src/esde.cpp", [
("GameEntry::Types(GameEntry::BACKCOVER | GameEntry::COVER |",
 "GameEntry::Types(GameEntry::BACKCOVER | GameEntry::BOX3D | GameEntry::COVER |")
])
patch("src/esde.h", [
("    QString getMediaFolder() override;\n",
 "    QString getMediaFolder() override;\n    QString getTexturesFolder() override;\n")
])
patch("src/esde.cpp", [
("QString Esde::getMediaFolder() {\n    return baseFolder() % \"/downloaded_media/\" % config->platform;\n}",
 "QString Esde::getMediaFolder() {\n    return baseFolder() % \"/downloaded_media/\" % config->platform;\n}\n\nQString Esde::getTexturesFolder() {\n    return config->mediaFolder % \"/physicalmedia\";\n}"),
("GameEntry::VIDEO | GameEntry::WHEEL);",
 "GameEntry::TEXTURE | GameEntry::VIDEO | GameEntry::WHEEL);")
])
patch("src/skyscraper.cpp", [
("    config.coversFolder = frontend->getCoversFolder();",
 "    config.coversFolder = frontend->getCoversFolder();\n    config.box3dsFolder = frontend->getBox3dsFolder();"),
("QStringList mediaDirs = {config.coversFolder,    config.screenshotsFolder,",
 "QStringList mediaDirs = {config.coversFolder,    config.box3dsFolder,\n                              config.screenshotsFolder,")
])


commit_patches()

print("Titlescreen core/cache/frontend patch applied.")
