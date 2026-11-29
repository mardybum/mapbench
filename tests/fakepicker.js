
            window.__saved = [];
            window.showSaveFilePicker = async (opts) => {
                const chunks = [];
                const name = (opts && opts.suggestedName) || 'unnamed';
                window.__savePickerCalls = (window.__savePickerCalls || 0) + 1; window.__saveOpts = JSON.stringify(opts);
                return { kind: 'file', name, getFile: async () => new File(chunks, name), createWritable: async () => ({
                    write: async (d) => { chunks.push(d instanceof Blob ? d : new Blob([d])); },
                    close: async () => {
                        const buf = new Uint8Array(await new Blob(chunks).arrayBuffer());
                        let bin = ''; for (let i = 0; i < buf.length; i++) bin += String.fromCharCode(buf[i]);
                        window.__saved.push({ name: (opts && opts.suggestedName) || 'unnamed', b64: btoa(bin) });
                    } }) };
            };
                    // Open side: the test puts {name, type, b64} into window.__nextUpload before clicking.
            window.__nextUpload = null;
            window.showOpenFilePicker = async (opts) => {
                const u = window.__nextUpload;
                if (!u) throw new DOMException('The user aborted a request.', 'AbortError');
                window.__nextUpload = null;
                const bin = atob(u.b64); const bytes = new Uint8Array(bin.length);
                for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
                const file = new File([bytes], u.name, { type: u.type || 'application/octet-stream' });
                return [{ kind: 'file', name: u.name, getFile: async () => file }];
            };
