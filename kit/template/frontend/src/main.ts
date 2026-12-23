import './ui/boot-scale';
import { hideBrowserMenu } from './ui/browser-menu';
import { startApp } from './app';
import './ui/themes';
import './ui/interface-size';
import './ui/prefs';
import './ui/desktop-entry';
import './ui/topbar';
import './ui/side-panel';
import './ui/menubar';
import './ui/titlebar';
import './ui/home';
import './ui/notes-view';
import './ui/commands-page';
import './ui/help';
import './ui/status';
import './ui/prefs-keys';
import { claimKey } from './io/api';
import { DOCK } from './io/transport';

hideBrowserMenu();

const agents = DOCK ? Promise.all([import('./dock-adapter'), import('./ui/prefs-agents')]) : Promise.resolve();

void Promise.allSettled([claimKey(), agents]).then(startApp);
