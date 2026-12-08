import * as T from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
window.THREE = Object.assign({}, T, { Reflector });
