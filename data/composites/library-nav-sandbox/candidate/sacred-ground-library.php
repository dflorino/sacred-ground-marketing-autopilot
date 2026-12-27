<?php
/**
* Plugin Name: Sacred Ground Library
* Plugin URI: https://shopsacredground.com
* Description: A curated library of blogs, books, movies, podcasts, and Sacred Sounds (artists, albums, playlists) — each entry is its own item with type, links, image, and description where applicable. Renders via [sg_library] and [sg_sacred_sounds] shortcodes. Rebuilt from scratch after the original staging-only version was lost in a staging/live sync; fully independent of the "Sacred Ground Upcoming Events" plugin (separate post types, separate option keys, no shared files).
* Version: 1.4.10
* Requires at least: 6.0
* Requires PHP: 7.4
* Author: Sacred Ground
* Author URI: https://shopsacredground.com
* Text Domain: sg-library
* License: GPL v2 or later
*/

if ( ! defined( 'ABSPATH' ) ) {
exit; // No direct access.
}

define( 'SG_LIB_VERSION', '1.4.10' );
define( 'SG_LIB_PLUGIN_FILE', __FILE__ );
define( 'SG_LIB_PLUGIN_DIR', plugin_dir_path( __FILE__ ) );
define( 'SG_LIB_PLUGIN_URL', plugin_dir_url( __FILE__ ) );

final class SG_Library {

const POST_TYPE = 'sg_library_item';
const META_TYPE = '_sg_lib_type';
const META_LINK = '_sg_lib_link';
const META_IMAGE = '_sg_lib_image';
const OPTION_SETTINGS = 'sg_lib_settings';
const SHORTCODE = 'sg_library';

private static $instance = null;

public static function instance() {
if ( null === self::$instance ) {
self::$instance = new self();
}
return self::$instance;
}

private function __construct() {
add_action( 'init', array( $this, 'register_post_type' ) );
add_action( 'init', array( $this, 'register_shortcode' ) );
add_action( 'init', array( $this, 'register_meta_fields' ) );
add_action( 'wp_enqueue_scripts', array( $this, 'enqueue_assets' ) );

add_action( 'add_meta_boxes', array( $this, 'register_meta_box' ) );
add_action( 'save_post_' . self::POST_TYPE, array( $this, 'save_meta_box' ) );

add_action( 'admin_menu', array( $this, 'register_settings_page' ) );
add_action( 'admin_init', array( $this, 'register_settings' ) );
add_action( 'admin_post_sg_lib_place_on_page', array( $this, 'handle_place_on_page' ) );

add_filter( 'manage_' . self::POST_TYPE . '_posts_columns', array( $this, 'admin_columns' ) );
add_action( 'manage_' . self::POST_TYPE . '_posts_custom_column', array( $this, 'admin_column_content' ), 10, 2 );
}

public function register_meta_fields() {
register_post_meta(
self::POST_TYPE,
self::META_TYPE,
array(
'type' => 'string',
'single' => true,
'default' => 'blog',
'show_in_rest' => true,
'sanitize_callback' => 'sanitize_key',
'auth_callback' => function () {
return current_user_can( 'edit_posts' );
},
)
);

register_post_meta(
self::POST_TYPE,
self::META_LINK,
array(
'type' => 'string',
'single' => true,
'default' => '',
'show_in_rest' => true,
'sanitize_callback' => 'esc_url_raw',
'auth_callback' => function () {
return current_user_can( 'edit_posts' );
},
)
);

register_post_meta(
self::POST_TYPE,
self::META_IMAGE,
array(
'type' => 'string',
'single' => true,
'default' => '',
'show_in_rest' => true,
'sanitize_callback' => 'esc_url_raw',
'auth_callback' => function () {
return current_user_can( 'edit_posts' );
},
)
);
register_post_meta(
self::POST_TYPE,
'_sg_lib_category',
array(
'type' => 'string',
'single' => true,
'default' => '',
'show_in_rest' => true,
'sanitize_callback' => 'sanitize_text_field',
'auth_callback' => function () {
return current_user_can( 'edit_posts' );
},
)
);

register_post_meta(
self::POST_TYPE,
'_sg_lib_apple_id',
array(
'type' => 'string',
'single' => true,
'default' => '',
'show_in_rest' => true,
'sanitize_callback' => 'sanitize_text_field',
'auth_callback' => function () {
return current_user_can( 'edit_posts' );
},
)
);
}

public function register_post_type() {
register_post_type(
self::POST_TYPE,
array(
'labels' => array(
'name' => 'Library Items',
'singular_name' => 'Library Item',
'add_new_item' => 'Add New Library Item',
'edit_item' => 'Edit Library Item',
'new_item' => 'New Library Item',
'view_item' => 'View Library Item',
'search_items' => 'Search Library Items',
'not_found' => 'No library items found',
'not_found_in_trash' => 'No library items found in Trash',
'all_items' => 'All Library Items',
'menu_name' => 'Library Items',
),
'public' => true,
'has_archive' => false,
'publicly_queryable' => true,
'exclude_from_search' => true,
'show_ui' => true,
'show_in_menu' => true,
'menu_icon' => 'dashicons-book-alt',
'menu_position' => 26,
'supports' => array( 'title', 'editor', 'thumbnail', 'excerpt' ),
'show_in_rest' => true,
'rewrite' => array( 'slug' => 'library-item' ),
)
);
}

public function register_meta_box() {
add_meta_box(
'sg_lib_details',
'Library Item Details',
array( $this, 'render_meta_box' ),
self::POST_TYPE,
'side',
'high'
);
}

public function get_types() {
return array(
'blog' => 'Article',
'book' => 'Book',
'movie' => 'Movie',
'podcast' => 'Podcast',
);
}

public function render_meta_box( $post ) {
wp_nonce_field( 'sg_lib_save_meta', 'sg_lib_meta_nonce' );

$type = get_post_meta( $post->ID, self::META_TYPE, true );
$link = get_post_meta( $post->ID, self::META_LINK, true );
$image = get_post_meta( $post->ID, self::META_IMAGE, true );
?>
<p>
<label for="sg_lib_type"><strong>Type</strong></label><br>
<select name="sg_lib_type" id="sg_lib_type" style="width:100%;">
<?php foreach ( $this->get_types() as $value => $label ) : ?>
<option value="<?php echo esc_attr( $value ); ?>" <?php selected( $type, $value ); ?>><?php echo esc_html( $label ); ?></option>
<?php endforeach; ?>
</select>
</p>
<p>
<label for="sg_lib_link"><strong>Link URL</strong></label><br>
<input type="url" name="sg_lib_link" id="sg_lib_link" style="width:100%;"
value="<?php echo esc_attr( $link ); ?>" placeholder="https://…">
<span class="description">Where the card sends visitors — the book's
Amazon/Bookshop page, the movie's streaming/trailer page, the
podcast episode, or the blog post itself. If left blank, the card
falls back to linking to this item's own (unlisted) page.</span>
</p>
<p>
<label for="sg_lib_image"><strong>Cover Image URL</strong></label><br>
<input type="url" name="sg_lib_image" id="sg_lib_image" style="width:100%;"
value="<?php echo esc_attr( $image ); ?>" placeholder="https://…">
<span class="description">Optional. A book cover, movie poster, or
podcast artwork URL. If left blank, falls back to this item's
Featured Image, then to a plain placeholder.</span>
</p>
<?php
}

public function save_meta_box( $post_id ) {
if ( ! isset( $_POST['sg_lib_meta_nonce'] ) || ! wp_verify_nonce( $_POST['sg_lib_meta_nonce'], 'sg_lib_save_meta' ) ) {
return;
}
if ( defined( 'DOING_AUTOSAVE' ) && DOING_AUTOSAVE ) {
return;
}
if ( ! current_user_can( 'edit_post', $post_id ) ) {
return;
}

if ( isset( $_POST['sg_lib_type'] ) && array_key_exists( $_POST['sg_lib_type'], $this->get_types() ) ) {
update_post_meta( $post_id, self::META_TYPE, sanitize_key( $_POST['sg_lib_type'] ) );
}

if ( isset( $_POST['sg_lib_link'] ) ) {
$link = trim( $_POST['sg_lib_link'] );
if ( '' !== $link ) {
update_post_meta( $post_id, self::META_LINK, esc_url_raw( $link ) );
} else {
delete_post_meta( $post_id, self::META_LINK );
}
}

if ( isset( $_POST['sg_lib_image'] ) ) {
$image = trim( $_POST['sg_lib_image'] );
if ( '' !== $image ) {
update_post_meta( $post_id, self::META_IMAGE, esc_url_raw( $image ) );
} else {
delete_post_meta( $post_id, self::META_IMAGE );
}
}
}

public function admin_columns( $columns ) {
$new = array();
foreach ( $columns as $key => $label ) {
$new[ $key ] = $label;
if ( 'title' === $key ) {
$new['sg_lib_type'] = 'Type';
$new['sg_lib_link'] = 'Link';
}
}
return $new;
}

public function admin_column_content( $column, $post_id ) {
if ( 'sg_lib_type' === $column ) {
$type = get_post_meta( $post_id, self::META_TYPE, true );
$types = $this->get_types();
echo esc_html( $types[ $type ] ?? '—' );
}
if ( 'sg_lib_link' === $column ) {
$link = get_post_meta( $post_id, self::META_LINK, true );
if ( $link ) {
printf( '<a href="%1$s" target="_blank" rel="noopener">%1$s</a>', esc_url( $link ) );
} else {
echo '—';
}
}
}

public function default_settings() {
return array(
'heading' => 'Library',
'subheading' => 'A living collection where science, spirit, and the curious mind meet.',
'search_placeholder' => 'Search the library…',
'target_page_id' => 0,
'default_image' => '',
);
}

public function get_settings() {
$saved = get_option( self::OPTION_SETTINGS, array() );
return wp_parse_args( $saved, $this->default_settings() );
}

public function register_settings_page() {
add_options_page(
'Sacred Ground Library',
'SG Library',
'manage_options',
'sg-library',
array( $this, 'render_settings_page' )
);
}

public function register_settings() {
register_setting( 'sg_lib_settings_group', self::OPTION_SETTINGS, array( $this, 'sanitize_settings' ) );
}

public function sanitize_settings( $input ) {
$defaults = $this->default_settings();
$clean = array();

$clean['heading'] = sanitize_text_field( $input['heading'] ?? $defaults['heading'] );
$clean['subheading'] = sanitize_text_field( $input['subheading'] ?? $defaults['subheading'] );
$clean['search_placeholder'] = sanitize_text_field( $input['search_placeholder'] ?? $defaults['search_placeholder'] );
$clean['target_page_id'] = intval( $input['target_page_id'] ?? 0 );
$clean['default_image'] = esc_url_raw( trim( $input['default_image'] ?? $defaults['default_image'] ) );

return $clean;
}

public function render_settings_page() {
if ( ! current_user_can( 'manage_options' ) ) {
return;
}

$s = $this->get_settings();

if ( isset( $_GET['placed'] ) ) {
$notices = array(
'1' => array( 'success', 'Added to the page. No further page editing needed.' ),
'already' => array( 'info', 'That page already has the shortcode on it — nothing changed.' ),
'missing_page' => array( 'error', 'Choose a page below first, then save, then click Place.' ),
'not_found' => array( 'error', "That page couldn't be found." ),
);
$notice = $notices[ $_GET['placed'] ] ?? null;
if ( $notice ) {
printf( '<div class="notice notice-%s is-dismissible"><p>%s</p></div>', esc_attr( $notice[0] ), esc_html( $notice[1] ) );
}
}
?>
<div class="wrap">
<h1>Sacred Ground Library</h1>
<p>Manage entries under <strong>Library Items</strong> in the left admin menu (each one is a
Blog / Book / Movie / Podcast with a Type and Link URL set in the side panel). This page
only controls the heading text and where the <code>[sg_library]</code> grid appears.</p>

<form method="post" action="options.php">
<?php settings_fields( 'sg_lib_settings_group' ); ?>
<table class="form-table" role="presentation">
<tr><th colspan="2"><h2>Display</h2></th></tr>
<tr>
<th><label for="sg_lib_heading">Heading</label></th>
<td><input type="text" class="regular-text" id="sg_lib_heading"
name="<?php echo esc_attr( self::OPTION_SETTINGS ); ?>[heading]"
value="<?php echo esc_attr( $s['heading'] ); ?>"></td>
</tr>
<tr>
<th><label for="sg_lib_subheading">Subheading</label></th>
<td><input type="text" class="regular-text" id="sg_lib_subheading"
name="<?php echo esc_attr( self::OPTION_SETTINGS ); ?>[subheading]"
value="<?php echo esc_attr( $s['subheading'] ); ?>"></td>
</tr>
<tr>
<th><label for="sg_lib_search_placeholder">Search box placeholder</label></th>
<td><input type="text" class="regular-text" id="sg_lib_search_placeholder"
name="<?php echo esc_attr( self::OPTION_SETTINGS ); ?>[search_placeholder]"
value="<?php echo esc_attr( $s['search_placeholder'] ); ?>"></td>
</tr>
<tr>
<th><label for="sg_lib_default_image">Default card image</label></th>
<td><input type="url" class="regular-text" id="sg_lib_default_image"
name="<?php echo esc_attr( self::OPTION_SETTINGS ); ?>[default_image]"
value="<?php echo esc_attr( $s['default_image'] ); ?>" placeholder="https://…">
<p class="description">Used for any item with no Cover Image URL and no Featured
Image set — replaces the plain gradient placeholder. Leave blank to keep the
gradient. Grab an image URL from the <a href="<?php echo esc_url( admin_url( 'upload.php' ) ); ?>">Media Library</a>.</p>
</td>
</tr>

<tr><th colspan="2"><h2>Where does this show up?</h2></th></tr>
<tr>
<th><label for="sg_lib_target_page_id">Page</label></th>
<td>
<?php
wp_dropdown_pages(
array(
'name' => self::OPTION_SETTINGS . '[target_page_id]',
'id' => 'sg_lib_target_page_id',
'selected' => $s['target_page_id'],
'show_option_none' => '— Choose a page —',
'option_none_value' => '0',
)
);
?>
<p class="description">Reference only — saving this here does not place the shortcode
by itself. Save, then use the button below to actually add
<code>[sg_library]</code> to that page's content (one-time; the page doesn't need
touching again after that).</p>
</td>
</tr>
</table>
<?php submit_button( 'Save Settings' ); ?>
</form>

<h2>Place shortcode on page</h2>
<p>Appends <code>[sg_library]</code> to the end of the page selected above. Safe to click more than
once — it checks first and won't add it twice.</p>
<form method="post" action="<?php echo esc_url( admin_url( 'admin-post.php' ) ); ?>">
<?php wp_nonce_field( 'sg_lib_place_on_page' ); ?>
<input type="hidden" name="action" value="sg_lib_place_on_page">
<?php submit_button( 'Place on Page', 'secondary' ); ?>
</form>
</div>
<?php
}

public function handle_place_on_page() {
if ( ! current_user_can( 'manage_options' ) || ! check_admin_referer( 'sg_lib_place_on_page' ) ) {
wp_die( 'Not allowed.' );
}

$settings = $this->get_settings();
$page_id = intval( $settings['target_page_id'] );

if ( ! $page_id ) {
wp_safe_redirect( admin_url( 'options-general.php?page=sg-library&placed=missing_page' ) );
exit;
}

$page = get_post( $page_id );
if ( ! $page ) {
wp_safe_redirect( admin_url( 'options-general.php?page=sg-library&placed=not_found' ) );
exit;
}

if ( false !== strpos( $page->post_content, '[' . self::SHORTCODE ) ) {
wp_safe_redirect( admin_url( 'options-general.php?page=sg-library&placed=already' ) );
exit;
}

wp_update_post(
array(
'ID' => $page_id,
'post_content' => $page->post_content . "\n\n[" . self::SHORTCODE . ']',
)
);

wp_safe_redirect( admin_url( 'options-general.php?page=sg-library&placed=1' ) );
exit;
}

public function register_shortcode() {
add_shortcode( self::SHORTCODE, array( $this, 'render_shortcode' ) );
}

public function enqueue_assets() {
wp_register_style( 'sg-lib-style', SG_LIB_PLUGIN_URL . 'assets/css/sg-library.css', array(), '1.4.10-beige' );
wp_enqueue_style( 'sg-lib-style' );
}

public function render_shortcode( $atts ) {
$atts = shortcode_atts( array( 'type' => '' ), (array) $atts, self::SHORTCODE );
$sg_lib_single_type = sanitize_key( $atts['type'] );
if ( in_array( $sg_lib_single_type, array( 'book', 'movie', 'podcast', 'article' ), true ) ) {
return $this->render_single_type_shortcode( $sg_lib_single_type );
}

$settings = $this->get_settings();
$types = $this->get_types();
$items = $this->get_all_library_cards();
$podcast_groups = $this->get_podcast_groups();

ob_start();
?>
<div class="sg-lib-wrap sg-lib-wrap">
<div class="sg-lib-hero">
<img
class="sg-lib-hero-img"
src="https://shopsacredground.com/wp-content/uploads/2B5DE61C-5576-494A-94FC-7288DEBCDA7B.png"
alt=""
data-hero-all="https://shopsacredground.com/wp-content/uploads/2B5DE61C-5576-494A-94FC-7288DEBCDA7B.png"
data-hero-blog="https://shopsacredground.com/wp-content/uploads/F08AA984-5F2B-4276-B36E-E2AB15DFC082.png"
data-hero-book="https://shopsacredground.com/wp-content/uploads/BCF523B4-D0AE-4121-B5FD-A3074B3BAF27.png"
data-hero-movie="https://shopsacredground.com/wp-content/uploads/4442A51E-3965-4F0D-A4A2-BC0F43F2EFB3.png"
data-hero-podcast="https://shopsacredground.com/wp-content/uploads/9680892B-4D64-4EDA-AD0D-014F03D5BD1F.png"
>
</div>
<?php if ( $settings['heading'] ) : ?>
<h2 class="sg-lib-heading"><?php echo esc_html( $settings['heading'] ); ?></h2>
<?php endif; ?>
<?php if ( $settings['subheading'] ) : ?>
<p class="sg-lib-subheading"><?php echo esc_html( $settings['subheading'] ); ?></p>
<?php endif; ?>

<div class="sg-lib-search-row">
<input type="text" class="sg-lib-search" placeholder="<?php echo esc_attr( $settings['search_placeholder'] ); ?>" aria-label="Search the library">
</div>

<div class="sg-lib-filters" role="tablist">
<button type="button" class="sg-lib-chip is-active" data-filter="all">Books, Articles &amp; Movies</button>
<?php foreach ( $types as $value => $label ) : ?>
<button type="button" class="sg-lib-chip" data-filter="<?php echo esc_attr( $value ); ?>"><?php echo esc_html( $label ); ?>s</button>
<?php endforeach; ?>
</div>

<?php if ( empty( $items ) ) : ?>
<p class="sg-lib-empty">Nothing in the library yet. Add items under <strong>Library Items</strong> in the admin menu, or publish a blog post.</p>
<?php else : ?>
<div class="sg-lib-grid">
<?php foreach ( $items as $item ) : ?>
<?php echo $this->render_card( $item ); ?>
<?php endforeach; ?>
</div>
<p class="sg-lib-no-results" hidden>No matches — try a different search or filter.</p>
<?php endif; ?>
<?php echo $this->render_podcast_section( $podcast_groups ); ?>
</div>
<div class="sg-lib-leave-modal" hidden role="dialog" aria-modal="true" aria-labelledby="sg-lib-leave-title">
<div class="sg-lib-leave-modal__backdrop"></div>
<div class="sg-lib-leave-modal__box">
<h3 class="sg-lib-leave-modal__title" id="sg-lib-leave-title">You&rsquo;re Leaving Sacred Ground</h3>
<p class="sg-lib-leave-modal__text">
This link opens a new tab, so your place in the Sacred Ground Library will
remain right here.
</p>
<p class="sg-lib-leave-modal__text">
When you&rsquo;re finished exploring, simply close the new tab or switch back
to this one to continue your journey.
</p>
<div class="sg-lib-leave-modal__actions">
<button type="button" class="sg-lib-leave-modal__cancel">Stay Here</button>
<a class="sg-lib-leave-modal__continue" href="#" target="_blank" rel="noopener">Continue</a>
</div>
</div>
</div>
<script>
(function() {
var wrap = document.currentScript.previousElementSibling;
if (!wrap || !wrap.classList || !wrap.classList.contains('sg-lib-wrap')) {
var wraps = document.querySelectorAll('.sg-lib-wrap');
wrap = wraps[wraps.length - 1];
}
if (!wrap) return;

var searchInput = wrap.querySelector('.sg-lib-search');
var chips = wrap.querySelectorAll('.sg-lib-chip');
var cards = wrap.querySelectorAll('.sg-lib-card');
var podcastSection = wrap.querySelector('.sg-lib-podcasts');
var heroImg = wrap.querySelector('.sg-lib-hero-img');
var gridEl = wrap.querySelector('.sg-lib-grid');
var noResults = wrap.querySelector('.sg-lib-no-results');
var activeFilter = 'all';

function applyFilters() {
var term = (searchInput && searchInput.value || '').trim().toLowerCase();
var visibleCount = 0;
cards.forEach(function(card) {
var matchesType = activeFilter === 'all' || card.dataset.type === activeFilter;
var haystack = (card.dataset.search || '');
var matchesSearch = term === '' || haystack.indexOf(term) !== -1;
var show = matchesType && matchesSearch;
card.hidden = !show;
if (show) visibleCount++;
});
if (noResults) {
noResults.hidden = visibleCount !== 0;
}

var isPodcastFilter = activeFilter === 'podcast';
if (podcastSection) { podcastSection.hidden = !(activeFilter === 'all' || isPodcastFilter); }
if (gridEl) { gridEl.hidden = isPodcastFilter; }
if (noResults && isPodcastFilter) { noResults.hidden = true; }
}

chips.forEach(function(chip) {
chip.addEventListener('click', function() {
chips.forEach(function(c) { c.classList.remove('is-active'); });
chip.classList.add('is-active');
activeFilter = chip.dataset.filter;
applyFilters();
if (heroImg) {
var heroSrc = heroImg.dataset['hero' + activeFilter.charAt(0).toUpperCase() + activeFilter.slice(1)] || heroImg.dataset.heroAll;
if (heroSrc) { heroImg.src = heroSrc; }
}
});
});

(function() {
var params = new URLSearchParams(window.location.search);
var requested = params.get('sg_filter');
if (!requested) return;
var match = null;
chips.forEach(function(c) {
if (c.dataset.filter === requested) match = c;
});
if (!match) return;
chips.forEach(function(c) { c.classList.remove('is-active'); });
match.classList.add('is-active');
activeFilter = requested;
applyFilters();
if (heroImg) {
var deepHeroSrc = heroImg.dataset['hero' + activeFilter.charAt(0).toUpperCase() + activeFilter.slice(1)] || heroImg.dataset.heroAll;
if (deepHeroSrc) { heroImg.src = deepHeroSrc; }
}
wrap.scrollIntoView({ block: 'start' });
})();

if (searchInput) {
searchInput.addEventListener('input', applyFilters);
}

var modal = wrap.parentElement ? wrap.parentElement.querySelector('.sg-lib-leave-modal') : null;
if (!modal) {
var modals = document.querySelectorAll('.sg-lib-leave-modal');
modal = modals[modals.length - 1];
}
if (modal) {
var continueLink = modal.querySelector('.sg-lib-leave-modal__continue');
var cancelBtn = modal.querySelector('.sg-lib-leave-modal__cancel');
var backdrop = modal.querySelector('.sg-lib-leave-modal__backdrop');

function closeModal() {
modal.hidden = true;
}

cards.forEach(function(card) {
if (card.dataset.external !== '1') return;
card.addEventListener('click', function(e) {
e.preventDefault();
continueLink.href = card.href;
modal.hidden = false;
});
});

if (continueLink) {
continueLink.addEventListener('click', function() {
closeModal();
});
}
if (cancelBtn) {
cancelBtn.addEventListener('click', closeModal);
}
if (backdrop) {
backdrop.addEventListener('click', closeModal);
}
document.addEventListener('keydown', function(e) {
if (e.key === 'Escape' && !modal.hidden) closeModal();
});
}
})();
</script>
<?php
return ob_get_clean();
}


private function get_podcast_groups() {
$query = new WP_Query(
array(
'post_type' => self::POST_TYPE,
'post_status' => 'publish',
'posts_per_page' => -1,
'no_found_rows' => true,
'meta_query' => array(
array(
'key' => self::META_TYPE,
'value' => 'podcast',
),
),
)
);

$groups = array();
foreach ( $query->posts as $post ) {
$cats_json = get_post_meta( $post->ID, '_sg_lib_category', true );
$cats = json_decode( $cats_json, true );
if ( ! is_array( $cats ) || empty( $cats ) ) {
$cats = array( 'More Podcasts' );
}
$row = array(
'title' => get_the_title( $post ),
'link' => get_post_meta( $post->ID, self::META_LINK, true ),
'apple_id' => get_post_meta( $post->ID, '_sg_lib_apple_id', true ),
'excerpt' => wp_trim_words( wp_strip_all_tags( get_the_excerpt( $post ) ), 18, '…' ),
);
foreach ( $cats as $cat ) {
if ( ! isset( $groups[ $cat ] ) ) {
$groups[ $cat ] = array();
}
$groups[ $cat ][] = $row;
}
}
wp_reset_postdata();

ksort( $groups );
foreach ( $groups as &$rows ) {
usort(
$rows,
function ( $a, $b ) {
return strcasecmp( $a['title'], $b['title'] );
}
);
}
unset( $rows );

return $groups;
}

private function render_podcast_section( $groups, $hidden = true ) {
if ( empty( $groups ) ) {
return '';
}
ob_start();
?>
<div class="sg-lib-podcasts"<?php if ( $hidden ) : ?> hidden<?php endif; ?>>
<nav class="sg-lib-podcast-nav">
<?php foreach ( $groups as $category => $rows ) : ?>
<a href="#sg-lib-cat-<?php echo esc_attr( sanitize_title( $category ) ); ?>"><?php echo esc_html( $category ); ?></a>
<?php endforeach; ?>
</nav>
<?php foreach ( $groups as $category => $rows ) : ?>
<h3 class="sg-lib-podcast-category" id="sg-lib-cat-<?php echo esc_attr( sanitize_title( $category ) ); ?>"><?php echo esc_html( $category ); ?></h3>
<ul class="sg-lib-podcast-list">
<?php foreach ( $rows as $row ) : ?>
<li class="sg-lib-podcast-row">
<span class="sg-lib-podcast-info">
<span class="sg-lib-podcast-title"><?php echo esc_html( $row['title'] ); ?></span>
<?php if ( ! empty( $row['excerpt'] ) ) : ?><span class="sg-lib-podcast-desc"><?php echo esc_html( $row['excerpt'] ); ?></span><?php endif; ?>
</span>
<?php if ( ! empty( $row['link'] ) ) : ?>
<a class="sg-lib-podcast-play sg-lib-podcast-play--link" href="<?php echo esc_url( $row['link'] ); ?>" target="_blank" rel="noopener" data-sg-lib-event="podcast_find_click" data-sg-lib-title="<?php echo esc_attr( $row['title'] ); ?>">
Find it &rarr;
</a>
<?php endif; ?>
</li>
<?php endforeach; ?>
</ul>
<?php endforeach; ?>
</div>
<?php
return ob_get_clean();
}

private function get_type_hero_map() {
return array(
'all' => 'https://shopsacredground.com/wp-content/uploads/2B5DE61C-5576-494A-94FC-7288DEBCDA7B.png',
'article' => 'https://shopsacredground.com/wp-content/uploads/F08AA984-5F2B-4276-B36E-E2AB15DFC082.png',
'book' => 'https://shopsacredground.com/wp-content/uploads/BCF523B4-D0AE-4121-B5FD-A3074B3BAF27.png',
'movie' => 'https://shopsacredground.com/wp-content/uploads/4442A51E-3965-4F0D-A4A2-BC0F43F2EFB3.png',
'podcast' => 'https://shopsacredground.com/wp-content/uploads/9680892B-4D64-4EDA-AD0D-014F03D5BD1F.png',
);
}

private function get_grouped_type_cards( $type ) {
$types = $this->get_types();
$default_image = $this->get_settings()['default_image'];
$query = new WP_Query(
array(
'post_type' => self::POST_TYPE,
'post_status' => 'publish',
'posts_per_page' => -1,
'no_found_rows' => true,
'meta_query' => array(
array(
'key' => self::META_TYPE,
'value' => $type,
),
),
)
);
$groups = array();
foreach ( $query->posts as $post ) {
$card = $this->card_data_from_library_item( $post->ID, $types );
if ( empty( $card['image'] ) && ! empty( $default_image ) ) {
$card['image'] = $default_image;
}
$cats_json = get_post_meta( $post->ID, '_sg_lib_category', true );
$cats = json_decode( $cats_json, true );
if ( ! is_array( $cats ) || empty( $cats ) ) {
$cats = array( 'More' );
}
foreach ( $cats as $cat ) {
if ( ! isset( $groups[ $cat ] ) ) {
$groups[ $cat ] = array();
}
$groups[ $cat ][] = $card;
}
}
wp_reset_postdata();
ksort( $groups );
foreach ( $groups as &$rows ) {
usort(
$rows,
function( $a, $b ) {
return strcasecmp( $a['title'], $b['title'] );
}
);
}
return $groups;
}

private function get_grouped_article_cards() {
$types = $this->get_types();
$default_image = $this->get_settings()['default_image'];
$query = new WP_Query(
array(
'post_type' => 'post',
'post_status' => 'publish',
'posts_per_page' => -1,
'no_found_rows' => true,
)
);
$groups = array();
foreach ( $query->posts as $post ) {
$card = $this->card_data_from_article( $post->ID, $types );
if ( empty( $card['image'] ) && ! empty( $default_image ) ) {
$card['image'] = $default_image;
}
$terms = get_the_category( $post->ID );
$names = array();
foreach ( $terms as $term ) {
if ( 'uncategorized' !== $term->slug ) {
$names[] = $term->name;
}
}
if ( empty( $names ) ) {
$names = array( 'General' );
}
foreach ( $names as $cat ) {
if ( ! isset( $groups[ $cat ] ) ) {
$groups[ $cat ] = array();
}
$groups[ $cat ][] = $card;
}
}
wp_reset_postdata();
ksort( $groups );
foreach ( $groups as &$rows ) {
usort(
$rows,
function( $a, $b ) {
return strcasecmp( $a['title'], $b['title'] );
}
);
}
return $groups;
}

private function render_grouped_grid( $groups ) {
if ( empty( $groups ) ) {
return '';
}
ob_start();
?>
<nav class="sg-lib-podcast-nav">
<?php foreach ( $groups as $category => $rows ) : ?>
<a href="#sg-lib-cat-<?php echo esc_attr( sanitize_title( $category ) ); ?>"><?php echo esc_html( $category ); ?></a>
<?php endforeach; ?>
</nav>
<?php foreach ( $groups as $category => $rows ) : ?>
<h3 class="sg-lib-podcast-category" id="sg-lib-cat-<?php echo esc_attr( sanitize_title( $category ) ); ?>"><?php echo esc_html( $category ); ?></h3>
<div class="sg-lib-grid">
<?php foreach ( $rows as $card ) : ?>
<?php echo $this->render_card( $card ); ?>
<?php endforeach; ?>
</div>
<?php endforeach; ?>
<?php
return ob_get_clean();
}

public function render_library_cross_nav( $current_type ) {
return $this->render_cross_nav( $current_type );
}

private function render_cross_nav( $current_type ) {
$links = array(
'article' => array( 'label' => 'Articles', 'url' => '/library-articles/' ),
'book' => array( 'label' => 'Books', 'url' => '/library-books/' ),
'reel' => array( 'label' => 'Galactic Reels', 'url' => '/library-adventures/' ),
'library' => array( 'label' => 'Library', 'url' => '/library/' ),
'movie' => array( 'label' => 'Movies', 'url' => '/library-movies/' ),
'sounds' => array( 'label' => 'Music / Sacred Sounds', 'url' => '/library-sacred-sounds/' ),
'podcast' => array( 'label' => 'Podcasts', 'url' => '/library-podcasts/' ),
);
uasort( $links, function ( $a, $b ) {
return strcasecmp( $a['label'], $b['label'] );
} );
ob_start();
?>
<nav class="sg-lib-podcast-nav" style="justify-content:center; margin-bottom:1.5rem;">
<?php foreach ( $links as $sg_lib_nav_key => $sg_lib_nav_link ) : ?>
<?php if ( $sg_lib_nav_key === $current_type ) { continue; } ?>
<a href="<?php echo esc_url( $sg_lib_nav_link['url'] ); ?>"><?php echo esc_html( $sg_lib_nav_link['label'] ); ?></a>
<?php endforeach; ?>
</nav>
<?php
return ob_get_clean();
}

private function render_single_type_shortcode( $type ) {
$hero_map = $this->get_type_hero_map();
$hero_src = isset( $hero_map[ $type ] ) ? $hero_map[ $type ] : $hero_map['all'];

if ( 'podcast' === $type ) {
$content = $this->render_podcast_section( $this->get_podcast_groups(), false );
} elseif ( 'article' === $type ) {
$content = $this->render_grouped_grid( $this->get_grouped_article_cards() );
} else {
$content = $this->render_grouped_grid( $this->get_grouped_type_cards( $type ) );
}

ob_start();
?>
<div class="sg-lib-wrap sg-lib-wrap">
<div class="sg-lib-hero">
<img class="sg-lib-hero-img" src="<?php echo esc_url( $hero_src ); ?>" alt="">
</div>
<?php echo $this->render_cross_nav( $type ); ?>
<?php if ( 'article' === $type ) : ?>
<p style="color:#FFFFFF; font-size:1.05rem; line-height:1.6; max-width:760px; margin:0 auto 1.5rem; text-align:center;">All articles in this section are written by Deneene.</p>
<?php endif; ?>
<?php echo $content; ?>
</div>
<div class="sg-lib-leave-modal" hidden role="dialog" aria-modal="true" aria-labelledby="sg-lib-leave-title">
<div class="sg-lib-leave-modal__backdrop"></div>
<div class="sg-lib-leave-modal__box">
<h3 class="sg-lib-leave-modal__title" id="sg-lib-leave-title">You&rsquo;re Leaving Sacred Ground</h3>
<p class="sg-lib-leave-modal__text">
This link opens a new tab, so your place in the Sacred Ground Library will
remain right here.
</p>
<p class="sg-lib-leave-modal__text">
When you&rsquo;re finished exploring, simply close the new tab or switch back
to this one to continue your journey.
</p>
<div class="sg-lib-leave-modal__actions">
<button type="button" class="sg-lib-leave-modal__cancel">Stay Here</button>
<a class="sg-lib-leave-modal__continue" href="#" target="_blank" rel="noopener">Continue</a>
</div>
</div>
</div>
<script>
(function() {
var wrap = document.currentScript.previousElementSibling;
if (!wrap || !wrap.classList || !wrap.classList.contains('sg-lib-wrap')) {
var wraps = document.querySelectorAll('.sg-lib-wrap');
wrap = wraps[wraps.length - 1];
}
if (!wrap) return;

var searchInput = wrap.querySelector('.sg-lib-search');
var chips = wrap.querySelectorAll('.sg-lib-chip');
var cards = wrap.querySelectorAll('.sg-lib-card');
var podcastSection = wrap.querySelector('.sg-lib-podcasts');
var heroImg = wrap.querySelector('.sg-lib-hero-img');
var gridEl = wrap.querySelector('.sg-lib-grid');
var noResults = wrap.querySelector('.sg-lib-no-results');
var activeFilter = 'all';

function applyFilters() {
var term = (searchInput && searchInput.value || '').trim().toLowerCase();
var visibleCount = 0;
cards.forEach(function(card) {
var matchesType = activeFilter === 'all' || card.dataset.type === activeFilter;
var haystack = (card.dataset.search || '');
var matchesSearch = term === '' || haystack.indexOf(term) !== -1;
var show = matchesType && matchesSearch;
card.hidden = !show;
if (show) visibleCount++;
});
if (noResults) {
noResults.hidden = visibleCount !== 0;
}

var isPodcastFilter = activeFilter === 'podcast';
if (podcastSection) { podcastSection.hidden = !(activeFilter === 'all' || isPodcastFilter); }
if (gridEl) { gridEl.hidden = isPodcastFilter; }
if (noResults && isPodcastFilter) { noResults.hidden = true; }
}

chips.forEach(function(chip) {
chip.addEventListener('click', function() {
chips.forEach(function(c) { c.classList.remove('is-active'); });
chip.classList.add('is-active');
activeFilter = chip.dataset.filter;
applyFilters();
if (heroImg) {
var heroSrc = heroImg.dataset['hero' + activeFilter.charAt(0).toUpperCase() + activeFilter.slice(1)] || heroImg.dataset.heroAll;
if (heroSrc) { heroImg.src = heroSrc; }
}
});
});

(function() {
var params = new URLSearchParams(window.location.search);
var requested = params.get('sg_filter');
if (!requested) return;
var match = null;
chips.forEach(function(c) {
if (c.dataset.filter === requested) match = c;
});
if (!match) return;
chips.forEach(function(c) { c.classList.remove('is-active'); });
match.classList.add('is-active');
activeFilter = requested;
applyFilters();
if (heroImg) {
var deepHeroSrc = heroImg.dataset['hero' + activeFilter.charAt(0).toUpperCase() + activeFilter.slice(1)] || heroImg.dataset.heroAll;
if (deepHeroSrc) { heroImg.src = deepHeroSrc; }
}
wrap.scrollIntoView({ block: 'start' });
})();

if (searchInput) {
searchInput.addEventListener('input', applyFilters);
}

var modal = wrap.parentElement ? wrap.parentElement.querySelector('.sg-lib-leave-modal') : null;
if (!modal) {
var modals = document.querySelectorAll('.sg-lib-leave-modal');
modal = modals[modals.length - 1];
}
if (modal) {
var continueLink = modal.querySelector('.sg-lib-leave-modal__continue');
var cancelBtn = modal.querySelector('.sg-lib-leave-modal__cancel');
var backdrop = modal.querySelector('.sg-lib-leave-modal__backdrop');

function closeModal() {
modal.hidden = true;
}

cards.forEach(function(card) {
if (card.dataset.external !== '1') return;
card.addEventListener('click', function(e) {
e.preventDefault();
continueLink.href = card.href;
modal.hidden = false;
});
});

if (continueLink) {
continueLink.addEventListener('click', function() {
closeModal();
});
}
if (cancelBtn) {
cancelBtn.addEventListener('click', closeModal);
}
if (backdrop) {
backdrop.addEventListener('click', closeModal);
}
document.addEventListener('keydown', function(e) {
if (e.key === 'Escape' && !modal.hidden) closeModal();
});
}
})();
</script>
<?php
return ob_get_clean();
}

private function get_all_library_cards() {
$types = $this->get_types();
$items = array();

$library_query = new WP_Query(
array(
'post_type' => self::POST_TYPE,
'post_status' => 'publish',
'posts_per_page' => -1,
'no_found_rows' => true,
'meta_query' => array(
array(
'key' => self::META_TYPE,
'value' => array( 'book', 'movie' ),
'compare' => 'IN',
),
),
)
);
foreach ( $library_query->posts as $post ) {
$items[] = $this->card_data_from_library_item( $post->ID, $types );
}
wp_reset_postdata();

$articles_query = new WP_Query(
array(
'post_type' => 'post',
'post_status' => 'publish',
'posts_per_page' => -1,
'no_found_rows' => true,
)
);
foreach ( $articles_query->posts as $post ) {
$items[] = $this->card_data_from_article( $post->ID, $types );
}
wp_reset_postdata();

$default_image = $this->get_settings()['default_image'];
if ( ! empty( $default_image ) ) {
foreach ( $items as &$item ) {
if ( empty( $item['image'] ) ) {
$item['image'] = $default_image;
}
}
unset( $item );
}

usort(
$items,
function ( $a, $b ) {
return strcasecmp( $a['title'], $b['title'] );
}
);

return $items;
}

private function card_data_from_library_item( $post_id, $types ) {
$type = get_post_meta( $post_id, self::META_TYPE, true );
$type = array_key_exists( $type, $types ) ? $type : 'book';
$link = get_post_meta( $post_id, self::META_LINK, true );
if ( empty( $link ) ) {
$link = get_permalink( $post_id );
}
$image = get_post_meta( $post_id, self::META_IMAGE, true );
if ( empty( $image ) ) {
$image = get_the_post_thumbnail_url( $post_id, 'medium' );
}
$excerpt = get_the_excerpt( $post_id );

return array(
'id' => $post_id,
'title' => get_the_title( $post_id ),
'excerpt' => wp_trim_words( wp_strip_all_tags( $excerpt ), 22, '…' ),
'image' => $image ? $image : '',
'link' => $link,
'type' => $type,
'type_label' => $types[ $type ],
);
}

private function card_data_from_article( $post_id, $types ) {
return array(
'id' => $post_id,
'title' => get_the_title( $post_id ),
'excerpt' => wp_trim_words( wp_strip_all_tags( get_the_excerpt( $post_id ) ), 22, '…' ),
'image' => get_the_post_thumbnail_url( $post_id, 'medium' ) ?: '',
'link' => get_permalink( $post_id ),
'type' => 'blog',
'type_label' => $types['blog'],
);
}

private function render_card( $item ) {
$search_haystack = strtolower( wp_strip_all_tags( $item['title'] . ' ' . $item['excerpt'] . ' ' . $item['type_label'] ) );

$is_external = ( 'blog' !== $item['type'] );
$host = $is_external ? wp_parse_url( $item['link'], PHP_URL_HOST ) : '';
$host = $host ? preg_replace( '/^www\./', '', $host ) : '';

ob_start();
?>
<a class="sg-lib-card" href="<?php echo esc_url( $item['link'] ); ?>" target="_blank" rel="noopener"
data-type="<?php echo esc_attr( $item['type'] ); ?>"
data-search="<?php echo esc_attr( $search_haystack ); ?>"
<?php if ( ! empty( $item['id'] ) ) : ?>data-sg-lib-id="<?php echo esc_attr( (string) $item['id'] ); ?>" <?php endif; ?><?php if ( $is_external ) : ?>data-external="1" data-host="<?php echo esc_attr( $host ); ?>"<?php endif; ?>>
<div class="sg-lib-card__image"<?php if ( $item['image'] ) : ?> style="background-image:url('<?php echo esc_url( $item['image'] ); ?>');"<?php endif; ?>>
<?php if ( ! $item['image'] ) : ?><span class="sg-lib-card__placeholder" aria-hidden="true"></span><?php endif; ?>
<span class="sg-lib-card__badge"><?php echo esc_html( $item['type_label'] ); ?></span>
</div>
<div class="sg-lib-card__body">
<h3 class="sg-lib-card__title"><?php echo esc_html( $item['title'] ); ?></h3>
<?php if ( $item['excerpt'] ) : ?><p class="sg-lib-card__excerpt"><?php echo esc_html( $item['excerpt'] ); ?></p><?php endif; ?>
</div>
</a>
<?php
return ob_get_clean();
}
}

$sounds_file = SG_LIB_PLUGIN_DIR . 'includes/class-sg-sacred-sounds.php';
if ( is_readable( $sounds_file ) ) {
require_once $sounds_file;
}

$metrics_bootstrap = SG_LIB_PLUGIN_DIR . 'includes/library-metrics-bootstrap.php';
if ( is_readable( $metrics_bootstrap ) ) {
require_once $metrics_bootstrap;
}


add_action( 'plugins_loaded', array( 'SG_Library', 'instance' ) );
add_action( 'plugins_loaded', 'sg_lib_boot_sacred_sounds', 20 );

function sg_lib_boot_sacred_sounds() {
if ( class_exists( 'SG_Sacred_Sounds' ) ) {
SG_Sacred_Sounds::instance();
}
}
