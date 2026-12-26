// Gestione delle finestre modali della rubrica.
// I gestori sono collegati al documento, quindi valgono anche per la tabella
// e per i form che vengono sostituiti dopo il caricamento della pagina.
$(function () {
    $.ajaxSetup({ cache: false });

    var modalElement = document.getElementById('myModal');
    var modal = bootstrap.Modal.getOrCreateInstance(modalElement);
    var $content = $('#myModalContent');

    // Mette nella finestra l'HTML ricevuto e attiva la validazione sul form, se c'è.
    function showContent(html) {
        $content.html(html);
        var $form = $content.find('form');
        if ($form.length) {
            $form.removeData('validator').removeData('unobtrusiveValidation');
            $.validator.unobtrusive.parse($form);
        }
    }

    function showError(message) {
        $content.load(errorUrl(), function () {
            $('#error-server').text(message || '');
            modal.show();
        });
    }

    function errorUrl() {
        return $('#replacetarget').data('error-url');
    }

    // Clic su un pulsante della tabella: carica la vista parziale e mostra la finestra.
    $(document).on('click', 'a[data-modal]', function (e) {
        e.preventDefault();
        $.get(this.href)
            .done(function (html) {
                showContent(html);
                modal.show();
            })
            .fail(function (xhr) {
                showError(xhr.status === 404 ? 'The address no longer exists.' : xhr.statusText);
            });
    });

    // Invio del form nella finestra: i dati partono con una chiamata AJAX.
    $content.on('submit', 'form', function (e) {
        e.preventDefault();
        var $form = $(this);
        if (!$form.valid()) {
            return;
        }

        var $buttons = $form.find('[type=submit]').prop('disabled', true);
        $.ajax({
            url: this.action,
            type: this.method,
            data: $form.serialize()
        }).done(function (result) {
            if (typeof result === 'string') {
                // Dati non validi: il server restituisce il form con i messaggi di errore.
                showContent(result);
            } else if (result.success) {
                modal.hide();
                $('#replacetarget').load(result.url);
            } else {
                // Errore nel salvataggio: il server indica la vista di errore da mostrare.
                $content.load(result.url, function () {
                    $('#error-server').text(result.error);
                });
            }
        }).fail(function (xhr) {
            showError(xhr.statusText);
        }).always(function () {
            $buttons.prop('disabled', false);
        });
    });

    // Alla chiusura la finestra torna vuota.
    modalElement.addEventListener('hidden.bs.modal', function () {
        $content.empty();
    });
});
