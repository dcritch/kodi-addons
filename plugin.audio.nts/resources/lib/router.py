from urllib.parse import urlencode

import xbmcaddon
import xbmcgui
import xbmcplugin

from resources.lib.streams import MIXTAPES, STREAMS

ADDON = xbmcaddon.Addon()
_ = ADDON.getLocalizedString
ICON = ADDON.getAddonInfo('icon')


def _build_url(base_url, **params):
    return f'{base_url}?{urlencode(params)}'


def _mixtape_proxy_base():
    if not ADDON.getSettingBool('enable_video_mixtapes'):
        return None
    return ADDON.getSettingString('proxy_url').strip() or None


def _make_listitem(stream, video=False):
    li = xbmcgui.ListItem(label=stream.label)
    li.setProperty('IsPlayable', 'true')
    li.setContentLookup(False)  # skip HEAD probe on the live stream URL

    if video:
        li.setMimeType('video/mp2t')  # proxy emits MPEG-TS; URL is extensionless so Kodi can't sniff it
        tag = li.getVideoInfoTag()
        tag.setTitle(stream.label)
        tag.setGenres(['Radio'])
    else:
        tag = li.getMusicInfoTag()
        tag.setTitle(stream.label)
        tag.setArtist('NTS Radio')
        tag.setGenres(['Radio'])

    li.setArt({'icon': ICON, 'thumb': ICON})
    return li


def list_root(base_url, handle):
    for stream in STREAMS:
        xbmcplugin.addDirectoryItem(handle, stream.url, _make_listitem(stream), isFolder=False)

    mixtapes_li = xbmcgui.ListItem(label=_(32001))  # "Mixtapes"
    mixtapes_li.setArt({'icon': 'DefaultMusicPlaylists.png'})
    xbmcplugin.addDirectoryItem(handle, _build_url(base_url, action='mixtapes'), mixtapes_li, isFolder=True)

    xbmcplugin.setContent(handle, 'songs')
    xbmcplugin.endOfDirectory(handle, cacheToDisc=False)


def list_mixtapes(handle):
    proxy_base = _mixtape_proxy_base()
    video = proxy_base is not None

    items = []
    for s in MIXTAPES:
        url = f'{proxy_base.rstrip("/")}/{s.id}' if video else s.url
        items.append((url, _make_listitem(s, video=video), False))

    xbmcplugin.addDirectoryItems(handle, items, len(items))
    xbmcplugin.setContent(handle, 'videos' if video else 'songs')
    xbmcplugin.endOfDirectory(handle, cacheToDisc=False)


def run(base_url, handle, params):
    if params.get('action') == 'mixtapes':
        list_mixtapes(handle)
    else:
        list_root(base_url, handle)
