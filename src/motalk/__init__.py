"""motalk - Widgets for talking to Python from a notebook"""

try:
    from importlib.metadata import version, PackageNotFoundError
except ImportError:
    # Python < 3.8
    from importlib_metadata import version, PackageNotFoundError

try:
    __version__ = version("motalk")
except PackageNotFoundError:
    __version__ = "unknown"

from anywidget import AnyWidget
import traitlets

class WebkitSpeechToTextWidget(AnyWidget):
    # Define the widget's properties
    transcript = traitlets.Unicode("").tag(sync=True)
    listening = traitlets.Bool(False).tag(sync=True)
    language = traitlets.Unicode("zh-cn").tag(sync=True)  # 新增语言属性

    _esm = """
    function render({ model, el }) {
      // Language map
      const translations = {
        en: {
          placeholder: 'Transcript will appear here...',
          start: 'Start Listening',
          stop: 'Stop Listening',
          notListening: 'Not listening',
          listening: 'Listening...'
        },
        'zh-cn': {
          placeholder: '转录内容将显示在这里...',
          start: '开始录音',
          stop: '停止录音',
          notListening: '未在录音',
          listening: '正在录音...'
        }
      };

      // Helper to get translation
      function t(key) {
        const lang = model.get('language') || 'en';
        return translations[lang]?.[key] || translations['en'][key];
      }

      // Create elements
      const container = document.createElement('div');
      container.className = 'speech-container';

      const display = document.createElement('div');
      display.className = 'transcript-display';
      display.textContent = model.get('transcript') || t('placeholder');

      const button = document.createElement('button');
      button.className = 'speech-button';
      button.textContent = t(model.get('listening') ? 'stop' : 'start');

      const status = document.createElement('div');
      status.className = 'status-indicator';
      status.textContent = model.get('listening') ? t('listening') : t('notListening');

      // Append elements
      container.appendChild(status);
      container.appendChild(display);
      container.appendChild(button);
      el.appendChild(container);

      let recognition = null;

      try {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        recognition = new SpeechRecognition();
        recognition.continuous = true;
        recognition.interimResults = true;

        recognition.onstart = () => {
          status.textContent = t('listening');
          status.classList.add('active');
          button.textContent = t('stop');
          model.set('listening', true);
          model.save_changes();
        };

        recognition.onresult = (event) => {
          let finalTranscript = '';
          let interimTranscript = '';

          for (let i = event.resultIndex; i < event.results.length; i++) {
            const transcript = event.results[i][0].transcript;
            if (event.results[i].isFinal) {
              finalTranscript += transcript;
            } else {
              interimTranscript += transcript;
            }
          }

          const fullTranscript = finalTranscript || interimTranscript;
          display.textContent = fullTranscript;
          model.set('transcript', fullTranscript);
          model.save_changes();
        };

        recognition.onerror = (event) => {
          console.error('Speech recognition error', event.error);
          status.textContent = `Error: ${event.error}`;
          status.classList.remove('active');
          button.textContent = t('start');
          model.set('listening', false);
          model.save_changes();
        };

        recognition.onend = () => {
          status.textContent = t('notListening');
          status.classList.remove('active');
          button.textContent = t('start');
          model.set('listening', false);
          model.save_changes();
        };

      } catch (error) {
        console.error('Speech recognition not supported', error);
        status.textContent = 'Speech recognition not supported in this browser';
        button.disabled = true;
      }

      const toggleListening = () => {
        if (!recognition) return;

        const isListening = model.get('listening');
        if (isListening) {
          recognition.stop();
        } else {
          recognition.start();
        }
      };

      button.addEventListener('click', toggleListening);

      model.on('change:trigger_listen', () => {
        if (model.get('trigger_listen')) {
          toggleListening();
          model.set('trigger_listen', false);
          model.save_changes();
        }
      });

      model.on('change:listening', () => {
        const isListening = model.get('listening');
        const currentlyListening = recognition && status.textContent.includes(t('listening'));

        if (isListening !== currentlyListening) {
          if (isListening) {
            if (recognition) recognition.start();
          } else {
            if (recognition) recognition.stop();
          }
        }

        button.textContent = isListening ? t('stop') : t('start');
        status.textContent = isListening ? t('listening') : t('notListening');
        status.classList.toggle('active', isListening);
      });

      model.on('change:transcript', () => {
        display.textContent = model.get('transcript') || t('placeholder');
      });

      // Handle language change
      model.on('change:language', () => {
        display.textContent = model.get('transcript') || t('placeholder');
        button.textContent = model.get('listening') ? t('stop') : t('start');
        status.textContent = model.get('listening') ? t('listening') : t('notListening');
      });
    }

    export default {render};
    """

    _css = """
    .speech-container {
      padding: 16px;
      border: 1px solid #ccc;
      border-radius: 8px;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
      background: #f8f9fa;
      max-width: 500px;
      text-align: center;
    }

    .transcript-display {
      font-size: 16px;
      margin: 16px 0;
      padding: 12px;
      min-height: 100px;
      border: 1px solid #ddd;
      border-radius: 4px;
      background: white;
      text-align: left;
      overflow-y: auto;
      color: #212529;
    }

    .speech-button {
      padding: 10px 20px;
      background: #4285f4;
      color: white;
      border: none;
      border-radius: 4px;
      font-size: 16px;
      cursor: pointer;
      transition: background 0.2s;
    }

    .speech-button:hover {
      background: #2b6cb0;
    }

    .speech-button:active {
      transform: scale(0.98);
    }

    .speech-button:disabled {
      background: #cccccc;
      cursor: not-allowed;
    }

    .status-indicator {
      font-size: 14px;
      color: #666;
      margin-bottom: 8px;
    }

    .status-indicator.active {
      color: #d23;
      font-weight: bold;
    }
    """

from anywidget import AnyWidget
import traitlets

class WebkitTextToSpeechWidget(AnyWidget):
    # 定义 widget 的属性，这些属性会在 Python 和 JavaScript 之间同步
    text = traitlets.Unicode("").tag(sync=True)  # 要朗读的文本
    pitch = traitlets.Float(1.0).tag(sync=True)  # 音调 (0.5 - 2.0)
    rate = traitlets.Float(1.0).tag(sync=True)   # 语速 (0.5 - 2.0)
    voice_uri = traitlets.Unicode("").tag(sync=True) # 选中的语音 URI
    is_speaking = traitlets.Bool(False).tag(sync=True) # 是否正在播放
    language = traitlets.Unicode("zh-cn").tag(sync=True) # 语言属性，支持 "en" 和 "zh-cn"

    _esm = """
    function render({ model, el }) {
        const synth = window.speechSynthesis;
        let voices = [];

        // Language map
        const translations = {
            en: {
                placeholder: 'Enter text to speak...',
                start: 'Play',
                stop: 'Stop',
                rateLabel: 'Rate',
                pitchLabel: 'Pitch',
                instruction: 'Enter some text in the input below and click "play" button to hear it. Change voices using the dropdown menu.'
            },
            'zh-cn': {
                placeholder: '请输入要朗读的文本...',
                start: '播放',
                stop: '停止',
                rateLabel: '语速',
                pitchLabel: '音调',
                instruction: '在下方输入框中输入文本，然后点击“播放”按钮收听。使用下拉菜单更改语音。'
            }
        };

        // Helper to get translation
        function t(key) {
            const lang = model.get('language') || 'en';
            return translations[lang]?.[key] || translations['en'][key];
        }

        // 获取并排序语音列表
        function populateVoiceList() {
            voices = synth.getVoices().sort(function (a, b) {
                const aname = a.name.toUpperCase();
                const bname = b.name.toUpperCase();
                if (aname < bname) return -1;
                else if (aname == bname) return 0;
                else return +1;
            });

            // 更新下拉菜单
            const currentVoiceUri = model.get('voice_uri');
            let selectedIndex = 0;
            voiceSelect.innerHTML = '';
            for (let i = 0; i < voices.length; i++) {
                const option = document.createElement('option');
                option.textContent = `${voices[i].name} (${voices[i].lang})`;
                if (voices[i].default) {
                    option.textContent += " -- DEFAULT";
                }
                option.setAttribute('data-uri', voices[i].voiceURI);
                voiceSelect.appendChild(option);

                // 设置当前选中的语音
                if (voices[i].voiceURI === currentVoiceUri) {
                    selectedIndex = i;
                }
            }
            voiceSelect.selectedIndex = selectedIndex;

            // 如果没有匹配的 URI，则默认选中第一个或标记为默认的
            if (voiceSelect.selectedIndex === -1 && voices.length > 0) {
                const defaultIndex = voices.findIndex(v => v.default);
                voiceSelect.selectedIndex = defaultIndex >= 0 ? defaultIndex : 0;
                // 更新模型中的 voice_uri 为实际选中的
                if (voices[voiceSelect.selectedIndex]) {
                    model.set('voice_uri', voices[voiceSelect.selectedIndex].voiceURI);
                    model.save_changes();
                }
            }
        }


        // --- 创建 UI 元素 (不使用 <form>) ---
        const container = document.createElement('div');
        container.className = 'tts-container';

        const instruction = document.createElement('p');
        instruction.textContent = t('instruction');

        // 使用 div 容器替代 form
        const controlsContainer = document.createElement('div');
        controlsContainer.className = 'tts-controls-container';

        const textarea = document.createElement('textarea');
        textarea.className = 'tts-textarea';
        textarea.placeholder = t('placeholder');
        textarea.value = model.get('text');

        // --- Rate 控件 ---
        const rateContainer = document.createElement('div');
        rateContainer.className = 'tts-slider-container';
        const rateLabel = document.createElement('label');
        rateLabel.textContent = t('rateLabel');
        const rateSlider = document.createElement('input');
        rateSlider.type = 'range';
        rateSlider.min = '0.5';
        rateSlider.max = '2';
        rateSlider.step = '0.1';
        rateSlider.value = model.get('rate');
        const rateValue = document.createElement('span');
        rateValue.className = 'tts-rate-value';
        rateValue.textContent = rateSlider.value;
        
        rateContainer.appendChild(rateLabel);
        rateContainer.appendChild(rateSlider);
        rateContainer.appendChild(rateValue);

        // --- Pitch 控件 ---
        const pitchContainer = document.createElement('div');
        pitchContainer.className = 'tts-slider-container';
        const pitchLabel = document.createElement('label');
        pitchLabel.textContent = t('pitchLabel');
        const pitchSlider = document.createElement('input');
        pitchSlider.type = 'range';
        pitchSlider.min = '0.5'; // 与参考 JS 保持一致，min 为 0.5
        pitchSlider.max = '2';
        pitchSlider.step = '0.1';
        pitchSlider.value = model.get('pitch');
        const pitchValue = document.createElement('span');
        pitchValue.className = 'tts-pitch-value';
        pitchValue.textContent = pitchSlider.value;
        
        pitchContainer.appendChild(pitchLabel);
        pitchContainer.appendChild(pitchSlider);
        pitchContainer.appendChild(pitchValue);

        // --- Voice 控件 ---
        const voiceSelect = document.createElement('select');
        voiceSelect.className = 'tts-voice-select'; // 添加类名方便样式

        // --- 按钮 ---
        const button = document.createElement('button');
        button.className = 'tts-button';
        button.textContent = model.get('is_speaking') ? t('stop') : t('start');

        // 组装 UI
        controlsContainer.appendChild(textarea);
        controlsContainer.appendChild(rateContainer);
        controlsContainer.appendChild(pitchContainer);
        controlsContainer.appendChild(voiceSelect);
        controlsContainer.appendChild(button);

        container.appendChild(instruction);
        container.appendChild(controlsContainer);
        el.appendChild(container);

        // --- 事件处理和功能函数 ---

        // 文本输入同步
        textarea.addEventListener('input', () => {
            model.set('text', textarea.value);
            model.save_changes();
        });

        // 滑块同步
        pitchSlider.addEventListener('input', () => {
            const value = pitchSlider.value;
            pitchValue.textContent = value;
            model.set('pitch', parseFloat(value));
            model.save_changes();
        });
        rateSlider.addEventListener('input', () => {
            const value = rateSlider.value;
            rateValue.textContent = value;
            model.set('rate', parseFloat(value));
            model.save_changes();
        });

        // 语音选择同步
        voiceSelect.addEventListener('change', () => {
            const selectedOption = voiceSelect.selectedOptions[0];
            if (selectedOption) {
                const selectedUri = selectedOption.getAttribute('data-uri');
                model.set('voice_uri', selectedUri);
                model.save_changes();
            }
        });

        // 朗读/停止功能
        function speak() {
            if (synth.speaking) {
                console.warn("SpeechSynthesis.speaking");
                return;
            }
            const textToSpeak = model.get('text');
            if (textToSpeak !== "") {
                const utterThis = new SpeechSynthesisUtterance(textToSpeak);

                utterThis.onend = function (event) {
                    console.log("SpeechSynthesisUtterance.onend");
                    model.set('is_speaking', false);
                    button.textContent = t('start');
                    model.save_changes();
                };

                utterThis.onerror = function (event) {
                    console.error("SpeechSynthesisUtterance.onerror", event);
                    model.set('is_speaking', false);
                    button.textContent = t('start');
                    model.save_changes();
                };

                // 设置语音
                const selectedUri = model.get('voice_uri');
                let selectedVoice = null;
                for (let i = 0; i < voices.length; i++) {
                    if (voices[i].voiceURI === selectedUri) {
                        selectedVoice = voices[i];
                        break;
                    }
                }
                // 如果没有匹配的 URI，使用默认语音
                if (!selectedVoice && voices.length > 0) {
                    selectedVoice = voices.find(v => v.default) || voices[0];
                }
                if (selectedVoice) {
                    utterThis.voice = selectedVoice;
                }

                utterThis.pitch = model.get('pitch');
                utterThis.rate = model.get('rate');

                synth.speak(utterThis);
                model.set('is_speaking', true);
                button.textContent = t('stop');
                model.save_changes();
            }
        }

        function stop() {
            if (synth.speaking) {
                synth.cancel();
                model.set('is_speaking', false);
                button.textContent = t('start');
                model.save_changes();
            }
        }

        // --- 按钮点击事件 ---
        button.addEventListener('click', (event) => {
            // 阻止任何默认的表单提交行为（虽然没有 form，但以防万一）
            event.preventDefault(); 
            if (model.get('is_speaking')) {
                stop();
            } else {
                speak();
            }
        });

        // --- 文本框回车事件 ---
        textarea.addEventListener('keydown', (event) => {
            if (event.key === 'Enter' && !event.shiftKey) { // Enter 键，但排除 Shift+Enter (用于换行)
                event.preventDefault(); // 阻止默认的换行行为（如果需要）
                speak(); // 触发播放
            }
        });

        // 监听模型属性变化以响应外部调用
        model.on('change:text', () => {
            textarea.value = model.get('text');
        });

        model.on('change:is_speaking', () => {
            const shouldBeSpeaking = model.get('is_speaking');
            const isCurrentlySpeaking = synth.speaking || synth.pending;

            if (shouldBeSpeaking && !isCurrentlySpeaking) {
                speak();
            } else if (!shouldBeSpeaking && isCurrentlySpeaking) {
                stop();
            }

            // 确保按钮文本与状态一致
            button.textContent = shouldBeSpeaking ? t('stop') : t('start');
        });

        // 当语音列表加载完成后，确保模型中的 voice_uri 是有效的
        // 或者设置为默认值
        setTimeout(() => {
             if (model.get('voice_uri') === "" && voices.length > 0) {
                 const defaultVoice = voices.find(v => v.default) || voices[0];
                 model.set('voice_uri', defaultVoice.voiceURI);
                 model.save_changes();
                 // 更新下拉菜单
                 for (let i = 0; i < voiceSelect.options.length; i++) {
                     if (voiceSelect.options[i].getAttribute('data-uri') === defaultVoice.voiceURI) {
                         voiceSelect.selectedIndex = i;
                         break;
                     }
                 }
             }
        }, 500); // 稍微延迟以确保 voices 已加载

        // 初始填充语音列表
        populateVoiceList();
        // 监听语音列表变化事件（某些浏览器需要）
        if (synth.onvoiceschanged !== undefined) {
            synth.onvoiceschanged = populateVoiceList;
        }

        // 处理语言切换
        model.on('change:language', () => {
            instruction.textContent = t('instruction');
            rateLabel.textContent = t('rateLabel');
            pitchLabel.textContent = t('pitchLabel');
            button.textContent = model.get('is_speaking') ? t('stop') : t('start');
            // 更新 placeholder
            textarea.placeholder = t('placeholder');
        });
    }

    export default { render };
    """

    _css = """
    .tts-container {
      padding: 16px;
      border: 1px solid #ccc;
      border-radius: 8px;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
      background: #f8f9fa;
      max-width: 600px;
      text-align: center;
    }

    .tts-controls-container {
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    .tts-textarea {
      width: 100%;
      height: 100px;
      padding: 8px;
      box-sizing: border-box;
      border: 1px solid #ccc;
      border-radius: 4px;
      font-size: 14px;
      margin-top: 8px; 
      resize: vertical;
    }

    .tts-slider-container {
      display: flex;
      justify-content: space-between;
      align-items: center;
      width: 100%;
      font-size: 14px;
      color: #333;
    }

    .tts-slider-container label {
      flex: 0 0 auto; 
    }

    .tts-slider-container input[type="range"] {
      flex: 1; 
      margin: 0 8px; 
    }

    .tts-slider-container span { 
      flex: 0 0 auto; 
      font-weight: bold;
    }

    .tts-voice-select { 
      width: 100%;
      padding: 4px;
      border: 1px solid #ccc;
      border-radius: 4px;
      font-size: 14px;
      box-sizing: border-box; 
    }

    .tts-button {
      padding: 10px 20px;
      background: #4285f4; 
      color: white;
      border: none;
      border-radius: 4px;
      font-size: 16px;
      cursor: pointer;
      transition: background 0.2s;
      margin-top: 4px; 
      align-self: center; 
    }

    .tts-button:hover {
      background: #2b6cb0;
    }

    .tts-button:active {
      transform: scale(0.98);
    }

    """
